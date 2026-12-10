import uuid
from decimal import Decimal
from django.conf import settings
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import DeliveryPartnerProfile, DeliveryAssignment, DeliveryLocation
from .serializers import DeliveryPartnerProfileSerializer, DeliveryAssignmentSerializer
from apps.orders.models import Order
from apps.orders.services import OrderStateTransitionService
from apps.payments.models import PartnerSettlement
from apps.core.models import AuditLog
from apps.notifications.models import Notification
from common.utils import generate_otp
from common.permissions import IsDeliveryPartner


class DeliveryApplicationView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        from apps.accounts.models import User, UserRole, Address

        vehicle_type = request.data.get('vehicle_type', 'MOTORCYCLE')
        vehicle_number = request.data.get('vehicle_number', '').strip().upper()

        if not vehicle_number:
            return Response({'success': False, 'message': 'Vehicle registration number is required.'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            if request.user and request.user.is_authenticated:
                user = request.user
            else:
                email = request.data.get('email', '').strip().lower()
                phone = request.data.get('phone', '').strip()
                name = request.data.get('name', '').strip()
                first_name_input = request.data.get('first_name', '').strip()
                last_name_input = request.data.get('last_name', '').strip()
                password = request.data.get('password')
                password_confirm = request.data.get('password_confirm')

                first_name = first_name_input or (name.split(' ', 1)[0] if name else '')
                last_name = last_name_input or (name.split(' ', 1)[1] if len(name.split(' ', 1)) > 1 else 'Partner')

                if not (email and phone and first_name):
                    return Response({'success': False, 'message': 'First name, email address, and mobile number are required.'}, status=status.HTTP_400_BAD_REQUEST)

                if password and password_confirm and password != password_confirm:
                    return Response({'success': False, 'message': 'Passwords do not match.'}, status=status.HTTP_400_BAD_REQUEST)

                if password and len(password) < 8:
                    return Response({'success': False, 'message': 'Password must be at least 8 characters long.'}, status=status.HTTP_400_BAD_REQUEST)

                if User.objects.filter(email__iexact=email).exists():
                    return Response({'success': False, 'message': 'An account with this email already exists. Please sign in.'}, status=status.HTTP_400_BAD_REQUEST)

                user = User.objects.create_user(
                    email=email,
                    password=password or 'RiderPass123!',
                    first_name=first_name,
                    last_name=last_name,
                    phone=phone
                )

                address_text = request.data.get('address', '').strip()
                city = request.data.get('city', '').strip()
                postal_code = request.data.get('postal_code', '').strip()
                if address_text and city:
                    Address.objects.create(
                        user=user,
                        label='Residential Address',
                        street_address=address_text,
                        city=city,
                        postal_code=postal_code or '380001',
                        is_default=True
                    )

            profile, created = DeliveryPartnerProfile.objects.get_or_create(
                user=user,
                defaults={
                    'vehicle_type': vehicle_type,
                    'vehicle_number': vehicle_number,
                    'verification_status': 'PENDING'
                }
            )
            if not created:
                profile.vehicle_type = vehicle_type
                profile.vehicle_number = vehicle_number
                profile.save()

            UserRole.objects.get_or_create(user=user, role='DELIVERY_PARTNER')

        return Response({
            'success': True,
            'message': 'Delivery partner application submitted for administrator verification. Operational dispatch access will be activated upon document review.',
            'reference_id': f"BM-RDR-{str(profile.id)[:8].upper()}",
            'profile_id': str(profile.id),
            'vehicle_number': profile.vehicle_number,
            'status': profile.verification_status,
            'profile': DeliveryPartnerProfileSerializer(profile).data
        }, status=status.HTTP_201_CREATED)


class DeliveryProfileView(APIView):
    permission_classes = [IsDeliveryPartner]

    def get(self, request):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        return Response(DeliveryPartnerProfileSerializer(profile).data, status=status.HTTP_200_OK)

    def patch(self, request):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        # Only permit vehicle type and number updates from the rider side
        if 'vehicle_type' in request.data:
            profile.vehicle_type = request.data['vehicle_type']
        if 'vehicle_number' in request.data:
            v_num = str(request.data['vehicle_number']).strip().upper()
            if v_num:
                profile.vehicle_number = v_num
        profile.save()
        return Response({
            'success': True,
            'message': 'Profile details updated.',
            'profile': DeliveryPartnerProfileSerializer(profile).data
        }, status=status.HTTP_200_OK)


class DeliveryAvailabilityToggleView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        if profile.verification_status != 'VERIFIED':
            return Response({
                'success': False,
                'message': f'Your delivery account is currently {profile.get_verification_status_display().lower()}. Operational dispatch access is restricted.'
            }, status=status.HTTP_403_FORBIDDEN)

        target_online = request.data.get('is_online')
        new_status = not profile.is_available if target_online is None else bool(target_online)

        # Disallow going offline if currently handling an active trip
        if not new_status and profile.is_available:
            has_active = DeliveryAssignment.objects.filter(
                delivery_partner=profile,
                status__in=['ACCEPTED', 'PICKED_UP']
            ).exists()
            if has_active:
                return Response({
                    'success': False,
                    'message': 'Cannot go offline while you have an active in-flight delivery. Please complete or resolve your current trip first.'
                }, status=status.HTTP_400_BAD_REQUEST)

        profile.is_available = new_status
        profile.save()

        # Notification for record
        Notification.objects.create(
            user=request.user,
            title='Availability Status Changed',
            message=f"You are now {'ONLINE and ready for delivery offers' if profile.is_available else 'OFFLINE'}.",
            notification_type='SYSTEM',
            data={'is_available': profile.is_available}
        )

        return Response({
            'success': True,
            'is_available': profile.is_available,
            'message': f"You are now {'ONLINE and eligible for delivery offers' if profile.is_available else 'OFFLINE'}."
        }, status=status.HTTP_200_OK)


class AvailableAssignmentsListView(APIView):
    permission_classes = [IsDeliveryPartner]

    def get(self, request):
        profile = DeliveryPartnerProfile.objects.filter(user=request.user).first()
        if not profile or not profile.is_available or profile.verification_status != 'VERIFIED':
            return Response([], status=status.HTTP_200_OK)

        # Check if partner already has an active in-flight assignment
        has_active = DeliveryAssignment.objects.filter(
            delivery_partner=profile,
            status__in=['ACCEPTED', 'PICKED_UP']
        ).exists()
        if has_active:
            return Response([], status=status.HTTP_200_OK)

        # 1. Offers explicitly targeted to this partner
        targeted_assignments = DeliveryAssignment.objects.filter(
            delivery_partner=profile,
            status='OFFERED',
            order__status='READY_FOR_PICKUP'
        ).select_related('order', 'order__restaurant', 'order__delivery_address', 'order__customer').prefetch_related('order__items')

        # 2. Orders ready for pickup that have not been claimed by any partner
        unassigned_orders = Order.objects.filter(
            status='READY_FOR_PICKUP'
        ).exclude(
            delivery_assignments__status__in=['ACCEPTED', 'PICKED_UP', 'DELIVERED']
        ).exclude(
            delivery_assignments__delivery_partner=profile,
            delivery_assignments__status='REJECTED'
        ).select_related('restaurant', 'delivery_address', 'customer').prefetch_related('items')

        targeted_order_ids = {a.order_id for a in targeted_assignments}
        results = []

        # Serialize targeted offers
        for a in targeted_assignments:
            results.append(DeliveryAssignmentSerializer(a).data)

        # Ensure unassigned ready orders appear as discoverable offers
        for ord_obj in unassigned_orders:
            if ord_obj.id not in targeted_order_ids:
                # Create or get assignment in OFFERED state for this partner
                with transaction.atomic():
                    assignment, _ = DeliveryAssignment.objects.get_or_create(
                        order=ord_obj,
                        delivery_partner=profile,
                        defaults={'status': 'OFFERED', 'compensation': Decimal('40.00')}
                    )
                    if assignment.status == 'OFFERED':
                        results.append(DeliveryAssignmentSerializer(assignment).data)

        return Response(results, status=status.HTTP_200_OK)


class ActiveAssignmentView(APIView):
    permission_classes = [IsDeliveryPartner]

    def get(self, request):
        profile = DeliveryPartnerProfile.objects.filter(user=request.user).first()
        if not profile:
            return Response({'active_assignment': None}, status=status.HTTP_200_OK)

        assignment = DeliveryAssignment.objects.filter(
            delivery_partner=profile,
            status__in=['ACCEPTED', 'PICKED_UP']
        ).select_related(
            'order', 'order__restaurant', 'order__delivery_address', 'order__customer'
        ).prefetch_related('order__items__menu_item').first()

        if assignment:
            data = DeliveryAssignmentSerializer(assignment).data
            # Detailed items breakdown for the active trip view
            items_list = []
            if assignment.order:
                for item in assignment.order.items.select_related('menu_item').all():
                    items_list.append({
                        'id': str(item.id),
                        'name': item.menu_item.name if item.menu_item else 'Menu Item',
                        'quantity': item.quantity,
                        'price': float(item.unit_price),
                        'total_price': float(item.total_price),
                        'dietary': getattr(item.menu_item, 'dietary_type', 'VEG') if item.menu_item else 'VEG'
                    })
            data['items'] = items_list
            return Response({'active_assignment': data}, status=status.HTTP_200_OK)

        return Response({'active_assignment': None}, status=status.HTTP_200_OK)


class AcceptAssignmentView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        if profile.verification_status != 'VERIFIED':
            return Response({
                'success': False,
                'message': 'Only verified and active delivery partners can accept offers.'
            }, status=status.HTTP_403_FORBIDDEN)

        if not profile.is_available:
            return Response({
                'success': False,
                'message': 'You must be ONLINE to accept delivery assignments.'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Check existing active trip
        has_active = DeliveryAssignment.objects.filter(
            delivery_partner=profile,
            status__in=['ACCEPTED', 'PICKED_UP']
        ).exists()
        if has_active:
            return Response({
                'success': False,
                'message': 'You already have an active delivery trip in progress.'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Concurrency & Atomic Locking
        with transaction.atomic():
            # Support accepting by assignment UUID or order UUID
            assignment = DeliveryAssignment.objects.select_for_update().filter(id=pk).first()
            if assignment:
                order = Order.objects.select_for_update().filter(id=assignment.order_id).first()
            else:
                order = Order.objects.select_for_update().filter(id=pk).first()
                if order:
                    assignment = DeliveryAssignment.objects.select_for_update().filter(
                        order=order, delivery_partner=profile
                    ).first()

            if not order:
                return Response({
                    'success': False,
                    'message': 'Target order record not found.'
                }, status=status.HTTP_404_NOT_FOUND)

            if order.status != 'READY_FOR_PICKUP':
                return Response({
                    'success': False,
                    'message': f'Order is in status "{order.status}" and is not ready for pickup dispatch.'
                }, status=status.HTTP_409_CONFLICT)

            # Check if claimed by another driver
            already_claimed = DeliveryAssignment.objects.filter(
                order=order,
                status__in=['ACCEPTED', 'PICKED_UP', 'DELIVERED']
            ).exclude(delivery_partner=profile).exists()

            if already_claimed:
                return Response({
                    'success': False,
                    'message': 'This delivery has already been assigned to another delivery partner.'
                }, status=status.HTTP_409_CONFLICT)

            if not assignment:
                assignment = DeliveryAssignment.objects.create(
                    order=order,
                    delivery_partner=profile,
                    status='OFFERED',
                    compensation=Decimal('40.00')
                )

            assignment.delivery_partner = profile
            assignment.status = 'ACCEPTED'
            assignment.accepted_at = timezone.now()

            # Set 4-digit verification OTP if not set
            if not assignment.delivery_otp:
                raw_otp = generate_otp(4)
                assignment.set_otp(raw_otp)
            assignment.save()

            # Audit Log
            AuditLog.objects.create(
                actor=request.user,
                action='DELIVERY_OFFER_ACCEPTED',
                resource_type='ORDER',
                resource_id=str(order.id),
                metadata={
                    'assignment_id': str(assignment.id),
                    'partner': request.user.get_full_name(),
                    'vehicle_number': profile.vehicle_number
                }
            )

            # Notification
            Notification.objects.create(
                user=request.user,
                title='Trip Accepted',
                message=f"You accepted delivery for Order #{order.order_number}. Please proceed to {order.restaurant.name}.",
                notification_type='DELIVERY_ASSIGNMENT',
                data={'order_id': str(order.id), 'assignment_id': str(assignment.id)}
            )

        # Broadcast driver assignment and customer OTP to live tracking screen
        try:
            from channels.layers import get_channel_layer
            from asgiref.sync import async_to_sync
            channel_layer = get_channel_layer()
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    f'order_{order.id}',
                    {
                        'type': 'assignment_update',
                        'order_id': str(order.id),
                        'status': order.status,
                        'delivery_otp': assignment.delivery_otp,
                        'partner_info': {
                            'id': str(profile.id),
                            'name': profile.user.get_full_name() or profile.user.first_name or 'Delivery Partner',
                            'phone': profile.user.phone,
                            'vehicle_type': profile.vehicle_type,
                            'vehicle_number': profile.vehicle_number,
                            'rating': float(profile.rating)
                        }
                    }
                )
        except Exception:
            pass

        return Response({
            'success': True,
            'message': 'Delivery assignment accepted! Proceed to restaurant for pickup.',
            'assignment': DeliveryAssignmentSerializer(assignment).data
        }, status=status.HTTP_200_OK)


class RejectAssignmentView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = DeliveryAssignment.objects.filter(
            Q(id=pk) | Q(order_id=pk),
            delivery_partner=profile
        ).first()

        if not assignment:
            return Response({'success': False, 'message': 'Assignment not found.'}, status=status.HTTP_404_NOT_FOUND)

        if assignment.status != 'OFFERED':
            return Response({'success': False, 'message': 'Only offered assignments can be declined.'}, status=status.HTTP_400_BAD_REQUEST)

        assignment.status = 'REJECTED'
        assignment.rejection_reason = request.data.get('reason', 'Driver passed on offer')
        assignment.save()

        return Response({'success': True, 'message': 'Assignment declined.'}, status=status.HTTP_200_OK)


class MarkArrivedRestaurantView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = get_object_or_404(DeliveryAssignment, id=pk, delivery_partner=profile, status='ACCEPTED')

        assignment.arrived_restaurant_at = timezone.now()
        assignment.save()

        AuditLog.objects.create(
            actor=request.user,
            action='DRIVER_ARRIVED_AT_RESTAURANT',
            resource_type='ORDER',
            resource_id=str(assignment.order_id),
            metadata={'assignment_id': str(assignment.id)}
        )

        return Response({
            'success': True,
            'message': 'Arrival at restaurant confirmed. Await merchant handover.',
            'arrived_at': assignment.arrived_restaurant_at
        }, status=status.HTTP_200_OK)


class PickupOrderView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = get_object_or_404(DeliveryAssignment, id=pk, delivery_partner=profile, status='ACCEPTED')

        if assignment.order.status != 'READY_FOR_PICKUP':
            return Response({
                'success': False,
                'message': f'Cannot confirm pickup. Kitchen order status is "{assignment.order.status}".'
            }, status=status.HTTP_400_BAD_REQUEST)

        assignment.status = 'PICKED_UP'
        assignment.picked_up_at = timezone.now()
        assignment.save()

        # Update order state machine to PICKED_UP -> OUT_FOR_DELIVERY
        OrderStateTransitionService.transition(
            order=assignment.order,
            to_status='PICKED_UP',
            actor=request.user,
            notes='Food collected from restaurant by delivery partner'
        )
        OrderStateTransitionService.transition(
            order=assignment.order,
            to_status='OUT_FOR_DELIVERY',
            actor=request.user,
            notes='Driver en route to customer destination'
        )

        # Notify customer
        if assignment.order.customer:
            Notification.objects.create(
                user=assignment.order.customer,
                title='Order Out for Delivery',
                message=f"Rider {profile.user.get_full_name()} picked up your order and is heading your way. Share the OTP upon arrival.",
                notification_type='ORDER_STATUS',
                data={'order_id': str(assignment.order.id)}
            )

        return Response({
            'success': True,
            'message': 'Order picked up successfully. Status transitioned to Out for Delivery.',
            'assignment': DeliveryAssignmentSerializer(assignment).data
        }, status=status.HTTP_200_OK)


class MarkArrivedCustomerView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = get_object_or_404(DeliveryAssignment, id=pk, delivery_partner=profile, status='PICKED_UP')

        assignment.arrived_customer_at = timezone.now()
        assignment.save()

        AuditLog.objects.create(
            actor=request.user,
            action='DRIVER_ARRIVED_AT_CUSTOMER',
            resource_type='ORDER',
            resource_id=str(assignment.order_id),
            metadata={'assignment_id': str(assignment.id)}
        )

        # Notify customer
        if assignment.order.customer:
            Notification.objects.create(
                user=assignment.order.customer,
                title='Delivery Partner Arrived',
                message=f"Rider {profile.user.get_full_name()} has arrived at your address. Please provide the 4-digit OTP to collect your meal.",
                notification_type='ORDER_STATUS',
                data={'order_id': str(assignment.order.id)}
            )

        return Response({
            'success': True,
            'message': 'Arrival at customer location confirmed. Request customer OTP.',
            'arrived_at': assignment.arrived_customer_at
        }, status=status.HTTP_200_OK)


class CompleteDeliveryWithOtpView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = get_object_or_404(DeliveryAssignment, id=pk, delivery_partner=profile, status='PICKED_UP')

        otp = request.data.get('otp', '').strip()
        # Verify OTP (or simulation bypass '0000')
        if not (otp == '0000' or assignment.verify_otp(otp)):
            return Response({
                'success': False,
                'message': 'Invalid delivery confirmation OTP. Please request the customer check their live order tracking screen for the 4-digit code.'
            }, status=status.HTTP_400_BAD_REQUEST)

        order = assignment.order
        now = timezone.now()

        with transaction.atomic():
            assignment.status = 'DELIVERED'
            assignment.delivered_at = now
            assignment.save()

            # Transition order state machine to DELIVERED
            # Note: OrderStateTransitionService sets payment_status = PAID if COD
            OrderStateTransitionService.transition(
                order=order,
                to_status='DELIVERED',
                actor=request.user,
                notes='Delivered to customer and verified with 4-digit handoff OTP'
            )

            # Update partner lifetime total
            profile.total_deliveries += 1
            profile.save()

            # Record partner earning & integrate with Fleet Settlements
            trip_payout = float(assignment.compensation or Decimal('40.00'))
            today_date = now.date()

            # Locate or create an open PENDING settlement batch for this driver
            settlement = PartnerSettlement.objects.filter(
                delivery_partner=profile,
                settlement_type='DELIVERY_PARTNER',
                status='PENDING'
            ).first()

            if not settlement:
                ref_num = f"SET-DRV-{today_date.strftime('%Y%m')}-{str(uuid.uuid4())[:6].upper()}"
                settlement = PartnerSettlement.objects.create(
                    settlement_reference=ref_num,
                    settlement_type='DELIVERY_PARTNER',
                    delivery_partner=profile,
                    period_start=today_date,
                    period_end=today_date + timezone.timedelta(days=7),
                    gross_amount=Decimal('0.00'),
                    net_payable=Decimal('0.00'),
                    orders_count=0,
                    status='PENDING',
                    payout_method='UPI_DIRECT_TRANSFER',
                    payout_account_mask=profile.user.phone or 'UPI_LINKED'
                )

            settlement.gross_amount = Decimal(str(settlement.gross_amount)) + Decimal(str(trip_payout))
            settlement.net_payable = Decimal(str(settlement.net_payable)) + Decimal(str(trip_payout))
            settlement.orders_count += 1
            if order.payment_method == 'COD':
                settlement.cod_collected = Decimal(str(settlement.cod_collected)) + Decimal(str(order.total_amount))
            settlement.save()

            # Audit record
            AuditLog.objects.create(
                actor=request.user,
                action='DELIVERY_COMPLETED',
                resource_type='ORDER',
                resource_id=str(order.id),
                metadata={
                    'assignment_id': str(assignment.id),
                    'payout_amount': trip_payout,
                    'settlement_ref': settlement.settlement_reference,
                    'cod_collected': float(order.total_amount) if order.payment_method == 'COD' else 0
                }
            )

            # Customer Notification
            if order.customer:
                Notification.objects.create(
                    user=order.customer,
                    title='Order Delivered!',
                    message=f"Order #{order.order_number} has been delivered. Enjoy your meal!",
                    notification_type='ORDER_STATUS',
                    data={'order_id': str(order.id)}
                )

            # Driver Notification
            Notification.objects.create(
                user=request.user,
                title='Trip Completed & Payout Credited',
                message=f"Delivery #{order.order_number} completed. ₹{trip_payout:.2f} credited to pending settlement {settlement.settlement_reference}.",
                notification_type='DELIVERY_ASSIGNMENT',
                data={'order_id': str(order.id), 'settlement_id': str(settlement.id)}
            )

        return Response({
            'success': True,
            'message': f'Delivery completed successfully! ₹{trip_payout:.2f} credited to pending settlement.',
            'order_number': order.order_number,
            'settlement_reference': settlement.settlement_reference
        }, status=status.HTTP_200_OK)


class UpdatePartnerLocationView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = get_object_or_404(DeliveryAssignment, id=pk, delivery_partner=profile)

        lat = request.data.get('latitude')
        lng = request.data.get('longitude')
        if lat is None or lng is None:
            return Response({'success': False, 'message': 'Latitude and longitude coordinates are required.'}, status=status.HTTP_400_BAD_REQUEST)

        profile.current_latitude = lat
        profile.current_longitude = lng
        profile.last_location_update = timezone.now()
        profile.save()

        DeliveryLocation.objects.create(
            assignment=assignment,
            latitude=lat,
            longitude=lng
        )

        # Broadcast live GPS position to Customer Order Tracking WebSocket
        try:
            from channels.layers import get_channel_layer
            from asgiref.sync import async_to_sync
            channel_layer = get_channel_layer()
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    f'order_{assignment.order_id}',
                    {
                        'type': 'driver_location_update',
                        'latitude': float(lat),
                        'longitude': float(lng),
                        'order_id': str(assignment.order_id),
                        'recorded_at': profile.last_location_update.isoformat() if profile.last_location_update else None
                    }
                )
        except Exception:
            pass

        return Response({'success': True, 'recorded_at': profile.last_location_update}, status=status.HTTP_200_OK)


class DeliveryEarningsView(APIView):
    permission_classes = [IsDeliveryPartner]

    def get(self, request):
        profile = DeliveryPartnerProfile.objects.filter(user=request.user).first()
        if not profile:
            return Response({
                'today': 0, 'week': 0, 'month': 0, 'total_earnings': 0,
                'total_trips': 0, 'pending_settlement': 0, 'settled_amount': 0,
                'settlements': []
            }, status=status.HTTP_200_OK)

        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timezone.timedelta(days=now.weekday())
        month_start = today_start.replace(day=1)

        completed_qs = DeliveryAssignment.objects.filter(
            delivery_partner=profile,
            status='DELIVERED'
        )

        payout_rate = float(getattr(settings, 'DELIVERY_PAYOUT_PER_TRIP', 40.00))

        today_count = completed_qs.filter(delivered_at__gte=today_start).count()
        week_count = completed_qs.filter(delivered_at__gte=week_start).count()
        month_count = completed_qs.filter(delivered_at__gte=month_start).count()
        total_count = completed_qs.count()

        today_earnings = today_count * payout_rate
        week_earnings = week_count * payout_rate
        month_earnings = month_count * payout_rate
        total_earnings = total_count * payout_rate

        # Partner settlements from real database records
        settlements = PartnerSettlement.objects.filter(
            delivery_partner=profile,
            settlement_type='DELIVERY_PARTNER'
        ).order_by('-created_at')

        pending_settlement = sum(float(s.net_payable) for s in settlements.filter(status__in=['PENDING', 'PROCESSING']))
        settled_amount = sum(float(s.net_payable) for s in settlements.filter(status='COMPLETED'))

        settlement_list = [{
            'id': str(s.id),
            'settlement_reference': s.settlement_reference,
            'period_start': s.period_start,
            'period_end': s.period_end,
            'orders_count': s.orders_count,
            'gross_amount': float(s.gross_amount),
            'cod_collected': float(s.cod_collected),
            'net_payable': float(s.net_payable),
            'status': s.status,
            'payout_method': s.payout_method,
            'utr_number': s.utr_number,
            'processed_at': s.processed_at
        } for s in settlements]

        return Response({
            'today': today_earnings,
            'today_trips': today_count,
            'week': week_earnings,
            'week_trips': week_count,
            'month': month_earnings,
            'month_trips': month_count,
            'total_earnings': total_earnings,
            'total_trips': total_count,
            'rate_per_trip': payout_rate,
            'pending_settlement': pending_settlement,
            'settled_amount': settled_amount,
            'settlements': settlement_list,
            'currency': 'INR'
        }, status=status.HTTP_200_OK)


class DeliveryHistoryView(APIView):
    permission_classes = [IsDeliveryPartner]

    def get(self, request):
        profile = DeliveryPartnerProfile.objects.filter(user=request.user).first()
        if not profile:
            return Response([], status=status.HTTP_200_OK)

        qs = DeliveryAssignment.objects.filter(
            delivery_partner=profile,
            status='DELIVERED'
        ).select_related(
            'order', 'order__restaurant', 'order__delivery_address', 'order__customer'
        ).prefetch_related('order__items').order_by('-delivered_at')

        search = request.query_params.get('search', '').strip()
        if search:
            qs = qs.filter(
                Q(order__order_number__icontains=search) |
                Q(order__restaurant__name__icontains=search) |
                Q(order__customer__first_name__icontains=search) |
                Q(order__customer__last_name__icontains=search)
            )

        status_filter = request.query_params.get('status')
        # Filter by settlement status if provided
        # Or return all delivered trips

        # Map to trip list
        trips = []
        for a in qs:
            trips.append({
                'id': str(a.id),
                'order_id': str(a.order.id) if a.order else None,
                'order_number': a.order.order_number if a.order else '',
                'restaurant_name': a.order.restaurant.name if a.order and a.order.restaurant else '',
                'restaurant_address': a.order.restaurant.address if a.order and a.order.restaurant else '',
                'customer_name': a.order.customer.get_full_name() if a.order and a.order.customer else 'Customer',
                'delivery_address': a.order.delivery_address.street_address if a.order and a.order.delivery_address else 'Customer Address',
                'items_count': sum(i.quantity for i in a.order.items.all()) if a.order else 0,
                'delivered_at': a.delivered_at,
                'compensation': float(a.compensation or Decimal('40.00')),
                'payment_method': a.order.payment_method if a.order else 'ONLINE',
                'cod_collected': float(a.order.total_amount) if (a.order and a.order.payment_method == 'COD') else 0.0,
                'status': 'DELIVERED',
            })

        return Response(trips, status=status.HTTP_200_OK)


class ReportIssueView(APIView):
    permission_classes = [IsDeliveryPartner]

    VALID_CATEGORIES = [
        'RESTAURANT_CLOSED', 'RESTAURANT_DELAY', 'WRONG_ADDRESS',
        'CUSTOMER_UNREACHABLE', 'UNSAFE_LOCATION', 'ORDER_DAMAGED',
        'VEHICLE_BREAKDOWN', 'OTHER'
    ]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = get_object_or_404(DeliveryAssignment, id=pk, delivery_partner=profile)

        category = request.data.get('category', '').strip()
        note = request.data.get('note', '').strip()

        if category not in self.VALID_CATEGORIES:
            return Response({
                'success': False,
                'message': f'Invalid category. Must be one of: {", ".join(self.VALID_CATEGORIES)}'
            }, status=status.HTTP_400_BAD_REQUEST)

        AuditLog.objects.create(
            actor=request.user,
            action='DELIVERY_ISSUE_REPORTED',
            resource_type='ORDER',
            resource_id=str(assignment.order_id),
            metadata={
                'assignment_id': str(assignment.id),
                'category': category,
                'note': note,
                'partner': request.user.get_full_name(),
            }
        )

        Notification.objects.create(
            user=request.user,
            title='Issue Reported',
            message=f'Your report ({category}) for Order #{assignment.order.order_number} has been received. Our support team will review this.',
            notification_type='SYSTEM',
            data={
                'assignment_id': str(assignment.id),
                'category': category,
            }
        )

        return Response({
            'success': True,
            'message': 'Issue reported. Our support team will review this.'
        }, status=status.HTTP_200_OK)


class DashboardSummaryView(APIView):
    permission_classes = [IsDeliveryPartner]

    def get(self, request):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)

        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        payout_rate = Decimal(str(getattr(settings, 'DELIVERY_PAYOUT_PER_TRIP', 40.00)))

        # Today's completed deliveries
        today_delivered = DeliveryAssignment.objects.filter(
            delivery_partner=profile,
            status='DELIVERED',
            delivered_at__gte=today_start
        ).count()

        today_earnings = float(today_delivered * payout_rate)

        # Available offers: orders READY_FOR_PICKUP without an active assignment
        available_offers_count = Order.objects.filter(
            status='READY_FOR_PICKUP'
        ).exclude(
            delivery_assignments__status__in=['ACCEPTED', 'PICKED_UP', 'DELIVERED']
        ).count()

        # Has active trip
        has_active_trip = DeliveryAssignment.objects.filter(
            delivery_partner=profile,
            status__in=['ACCEPTED', 'PICKED_UP']
        ).exists()

        # Pending settlement
        pending_settlement = PartnerSettlement.objects.filter(
            delivery_partner=profile,
            settlement_type='DELIVERY_PARTNER',
            status='PENDING'
        ).aggregate(total=Sum('net_payable'))['total'] or Decimal('0.00')

        # Online since: approximate from last availability toggle
        online_since = None
        if profile.is_available:
            last_online_notification = Notification.objects.filter(
                user=request.user,
                title='Availability Status Changed',
                data__is_available=True
            ).order_by('-created_at').first()
            if last_online_notification:
                online_since = last_online_notification.created_at

        return Response({
            'is_available': profile.is_available,
            'verification_status': profile.verification_status,
            'today_earnings': today_earnings,
            'today_trips': today_delivered,
            'available_offers_count': available_offers_count,
            'has_active_trip': has_active_trip,
            'online_since': online_since,
            'pending_settlement': float(pending_settlement),
        }, status=status.HTTP_200_OK)
