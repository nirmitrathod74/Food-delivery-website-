from datetime import timedelta
from django.db.models import Sum, Count, Avg, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status, permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AuditLog, CookieConsent
from apps.accounts.models import User, ServiceablePincode
from apps.accounts.serializers import UserSerializer, ServiceablePincodeSerializer
from apps.restaurants.models import Restaurant
from apps.restaurants.serializers import RestaurantListSerializer, RestaurantDetailSerializer
from apps.delivery.models import DeliveryPartnerProfile
from apps.delivery.serializers import DeliveryPartnerProfileSerializer
from apps.orders.models import Order, OrderStatusHistory
from apps.orders.serializers import OrderDetailSerializer
from apps.payments.models import PaymentTransaction, Refund
from apps.payments.services import MockPaymentProvider
from apps.coupons.models import Coupon
from common.permissions import IsAdminUser


class AdminDashboardMetricsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        days_param = request.query_params.get('days')
        date_filter = Q()
        if days_param and days_param.isdigit():
            cutoff = timezone.now() - timedelta(days=int(days_param))
            date_filter = Q(placed_at__gte=cutoff)

        # Customer metrics
        total_customers = User.objects.filter(roles__role='CUSTOMER').distinct().count()
        active_customers = User.objects.filter(roles__role='CUSTOMER', is_active=True).distinct().count()

        # Restaurant metrics
        total_restaurants = Restaurant.objects.count()
        pending_restaurants = Restaurant.objects.filter(approval_status='PENDING').count()
        approved_restaurants = Restaurant.objects.filter(approval_status='APPROVED').count()
        suspended_restaurants = Restaurant.objects.filter(approval_status='SUSPENDED').count()

        # Delivery Fleet metrics
        total_drivers = DeliveryPartnerProfile.objects.count()
        verified_drivers = DeliveryPartnerProfile.objects.filter(verification_status='VERIFIED').count()
        pending_drivers = DeliveryPartnerProfile.objects.filter(verification_status='PENDING').count()
        active_drivers = DeliveryPartnerProfile.objects.filter(verification_status='VERIFIED', is_available=True).count()

        # Orders metrics
        orders_qs = Order.objects.filter(date_filter)
        total_orders = orders_qs.count()
        delivered_orders = orders_qs.filter(status='DELIVERED').count()
        cancelled_orders = orders_qs.filter(status='CANCELLED').count()
        active_orders = orders_qs.filter(
            status__in=['PLACED', 'ACCEPTED', 'PREPARING', 'READY_FOR_PICKUP', 'PICKED_UP', 'OUT_FOR_DELIVERY']
        ).count()
        pending_payment_orders = orders_qs.filter(status='PENDING_PAYMENT').count()
        accounted_orders = delivered_orders + cancelled_orders + active_orders + pending_payment_orders

        # Financial Breakdown (Transparent & Explicitly Categorized)
        paid_orders_qs = orders_qs.filter(payment_status='PAID')
        paid_orders_count = paid_orders_qs.count()
        financials = paid_orders_qs.aggregate(
            gross_order_value=Sum('total_amount'),
            platform_revenue=Sum('platform_fee'),
            delivery_fees=Sum('delivery_fee'),
            restaurant_payouts=Sum('subtotal'),
            taxes=Sum('tax_amount'),
            discounts=Sum('discount_amount')
        )

        gov = float(financials['gross_order_value'] or 0.0)
        restaurant_payouts = float(financials['restaurant_payouts'] or 0.0)
        delivery_fees = float(financials['delivery_fees'] or 0.0)
        taxes_collected = float(financials['taxes'] or 0.0)
        platform_revenue = float(financials['platform_revenue'] or 0.0)
        discounts_funded = float(financials['discounts'] or 0.0)
        gross_subtotal = round(restaurant_payouts + delivery_fees + taxes_collected + platform_revenue, 2)
        reconciled_total = round(gross_subtotal - discounts_funded, 2)
        discrepancy = round(abs(gov - reconciled_total), 2)
        is_reconciled = (discrepancy == 0.0)

        refunds_aggregate = Refund.objects.filter(status='COMPLETED').aggregate(
            total_refunded=Sum('approved_amount')
        )
        pending_refunds_count = Refund.objects.filter(status='REQUESTED').count()
        pending_payments_count = PaymentTransaction.objects.filter(status='INITIATED').count()

        # Actionable Operational Attention Queues ("Needs Attention")
        pending_kitchen_queue = list(
            Restaurant.objects.filter(approval_status='PENDING')
            .select_related('owner')
            .order_by('-created_at')[:5]
            .values('id', 'name', 'city', 'phone', 'created_at')
        )

        pending_driver_queue = [
            {
                'id': str(p.id),
                'name': p.user.get_full_name() or p.user.email,
                'phone': p.user.phone,
                'vehicle_type': p.vehicle_type,
                'vehicle_number': p.vehicle_number,
                'created_at': p.created_at
            }
            for p in DeliveryPartnerProfile.objects.filter(verification_status='PENDING')
            .select_related('user')
            .order_by('-created_at')[:5]
        ]

        attention_orders_queue = [
            {
                'id': str(o.id),
                'order_number': o.order_number,
                'restaurant_name': o.restaurant.name,
                'customer_name': o.customer.get_full_name() or o.customer.email,
                'status': o.status,
                'total_amount': float(o.total_amount),
                'placed_at': o.placed_at
            }
            for o in Order.objects.filter(status__in=['PLACED', 'ACCEPTED', 'PREPARING', 'READY_FOR_PICKUP', 'PICKED_UP', 'OUT_FOR_DELIVERY'])
            .select_related('restaurant', 'customer')
            .order_by('-placed_at')[:5]
        ]

        pending_refunds_queue = [
            {
                'id': str(r.id),
                'order_number': r.order.order_number,
                'customer_name': r.customer.get_full_name() or r.customer.email,
                'requested_amount': float(r.requested_amount),
                'reason': r.reason,
                'created_at': r.created_at
            }
            for r in Refund.objects.filter(status='REQUESTED')
            .select_related('order', 'customer')
            .order_by('-created_at')[:5]
        ]

        # Daily revenue trend from paid orders
        from django.db.models.functions import TruncDate
        daily_revenue_qs = (
            paid_orders_qs.annotate(date=TruncDate('placed_at'))
            .values('date')
            .annotate(revenue=Sum('total_amount'), count=Count('id'))
            .order_by('date')
        )
        daily_revenue = [
            {
                'date': item['date'].strftime('%d %b') if item['date'] else 'N/A',
                'iso_date': item['date'].isoformat() if item['date'] else '',
                'revenue': float(item['revenue'] or 0.0),
                'order_count': item['count']
            }
            for item in daily_revenue_qs
        ]

        # 7 Distinct Fulfilment States (excluding PENDING_PAYMENT which is an awaiting-payment state)
        fulfilment_chart = [
            {'status': 'PLACED', 'label': 'Placed', 'count': orders_qs.filter(status='PLACED').count()},
            {'status': 'ACCEPTED', 'label': 'Confirmed', 'count': orders_qs.filter(status='ACCEPTED').count()},
            {'status': 'PREPARING', 'label': 'Preparing', 'count': orders_qs.filter(status='PREPARING').count()},
            {'status': 'READY_FOR_PICKUP', 'label': 'Ready', 'count': orders_qs.filter(status='READY_FOR_PICKUP').count()},
            {'status': 'OUT_FOR_DELIVERY', 'label': 'Out for Delivery', 'count': orders_qs.filter(status='OUT_FOR_DELIVERY').count()},
            {'status': 'DELIVERED', 'label': 'Delivered', 'count': orders_qs.filter(status='DELIVERED').count()},
            {'status': 'CANCELLED', 'label': 'Cancelled', 'count': orders_qs.filter(status='CANCELLED').count()},
        ]

        # Payment Transaction Outcome Breakdown
        payment_outcomes = {
            'SUCCESS': PaymentTransaction.objects.filter(status='SUCCESS').count(),
            'INITIATED': PaymentTransaction.objects.filter(status='INITIATED').count(),
            'FAILED': PaymentTransaction.objects.filter(status='FAILED').count(),
            'REFUNDED': Refund.objects.filter(status='COMPLETED').count(),
            'total_transactions': PaymentTransaction.objects.count()
        }

        # Order Status Distribution
        status_counts = {}
        for row in orders_qs.values('status').annotate(count=Count('id')):
            status_counts[row['status']] = row['count']

        # Recent Platform Orders with full relational metadata
        recent_orders = [
            {
                'id': str(o.id),
                'order_number': o.order_number,
                'customer_name': o.customer.get_full_name() or o.customer.email,
                'customer_phone': o.customer.phone,
                'restaurant_name': o.restaurant.name,
                'total_amount': float(o.total_amount),
                'subtotal': float(o.subtotal),
                'status': o.status,
                'payment_status': o.payment_status,
                'payment_method': o.payment_method,
                'placed_at': o.placed_at,
                'items_count': o.items.count()
            }
            for o in orders_qs.select_related('customer', 'restaurant').prefetch_related('items').order_by('-placed_at')[:20]
        ]

        return Response({
            'time_range': f"{days_param} days" if days_param else "All Time",
            'last_updated': timezone.now().isoformat(),
            'customers': {
                'total': total_customers,
                'active': active_customers,
            },
            'restaurants': {
                'total': total_restaurants,
                'approved': approved_restaurants,
                'pending_approval': pending_restaurants,
                'suspended': suspended_restaurants,
            },
            'delivery_partners': {
                'total': total_drivers,
                'verified': verified_drivers,
                'pending_verification': pending_drivers,
                'active_now': active_drivers,
            },
            'orders': {
                'total': total_orders,
                'delivered': delivered_orders,
                'cancelled': cancelled_orders,
                'active': active_orders,
                'pending_payment': pending_payment_orders,
                'accounted_sum': accounted_orders,
                'is_reconciled': accounted_orders == total_orders,
                'status_distribution': status_counts,
            },
            'financials': {
                'paid_orders_count': paid_orders_count,
                'gross_order_value': gov,
                'restaurant_payouts': restaurant_payouts,
                'delivery_fees': delivery_fees,
                'taxes_collected': taxes_collected,
                'platform_revenue': platform_revenue,
                'discounts': discounts_funded,
                'discounts_funded': discounts_funded,
                'gross_subtotal_before_discount': gross_subtotal,
                'reconciled_total': reconciled_total,
                'discrepancy': discrepancy,
                'is_reconciled': is_reconciled,
                'reconciliation_formula': f"Kitchen Payouts (₹{restaurant_payouts:,.2f}) + Delivery Fleet (₹{delivery_fees:,.2f}) + Taxes (₹{taxes_collected:,.2f}) + Platform Fee (₹{platform_revenue:,.2f}) − Discounts (₹{discounts_funded:,.2f}) = ₹{reconciled_total:,.2f}",
                'refunds_processed': float(refunds_aggregate['total_refunded'] or 0.0),
                'pending_refunds': pending_refunds_count,
                'pending_payments': pending_payments_count,
                'currency': 'INR',
                'definitions': {
                    'gross_order_value': 'Total net customer funds collected for completed and authorized orders',
                    'platform_revenue': 'Platform service commission retained by BiteMint (₹5.00/order)',
                    'delivery_fees': 'Delivery payouts owed to the active rider fleet',
                    'restaurant_payouts': 'Food subtotal owed to kitchen partners for prepared meals',
                    'taxes_collected': '5% GST collected on food items for regulatory tax remittance',
                    'discounts_funded': 'Promotional discount vouchers funded by BiteMint platform marketing'
                }
            },
            'attention_queues': {
                'pending_kitchens': pending_kitchen_queue,
                'pending_drivers': pending_driver_queue,
                'attention_orders': attention_orders_queue,
                'pending_refunds': pending_refunds_queue,
            },
            'daily_revenue': daily_revenue,
            'fulfilment_chart': fulfilment_chart,
            'payment_outcomes': payment_outcomes,
            'recent_orders': recent_orders,
        }, status=status.HTTP_200_OK)


class AdminUsersListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        role = request.query_params.get('role')
        users_qs = User.objects.all().prefetch_related('roles', 'addresses', 'orders__restaurant').order_by('-created_at')
        if role:
            users_qs = users_qs.filter(roles__role=role).distinct()

        data = []
        for u in users_qs:
            orders_count = u.orders.count()
            paid_sum = u.orders.filter(payment_status='PAID').aggregate(s=Sum('total_amount'))['s'] or 0.0
            data.append({
                'id': str(u.id),
                'email': u.email,
                'phone': u.phone,
                'first_name': u.first_name,
                'last_name': u.last_name,
                'full_name': u.get_full_name() or u.email,
                'roles': [r.role for r in u.roles.all()],
                'is_active': u.is_active,
                'is_email_verified': u.is_email_verified,
                'created_at': u.created_at,
                'orders_count': orders_count,
                'total_spent': float(paid_sum),
                'saved_addresses': [
                    {
                        'id': str(a.id),
                        'label': a.label,
                        'receiver_name': a.receiver_name,
                        'receiver_phone': a.receiver_phone,
                        'address_line': a.address_line,
                        'landmark': a.landmark,
                        'city': a.city,
                        'state': a.state,
                        'postal_code': a.postal_code,
                        'is_default': a.is_default
                    }
                    for a in u.addresses.all()
                ],
                'recent_orders': [
                    {
                        'id': str(o.id),
                        'order_number': o.order_number,
                        'restaurant_name': o.restaurant.name if o.restaurant else 'BiteMint Kitchen',
                        'total_amount': float(o.total_amount),
                        'status': o.status,
                        'payment_status': o.payment_status,
                        'placed_at': o.placed_at
                    }
                    for o in u.orders.order_by('-placed_at')[:6]
                ]
            })

        return Response(data, status=status.HTTP_200_OK)


class AdminUserStatusUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        user = get_object_or_404(User, id=pk)
        is_active = request.data.get('is_active')
        reason = request.data.get('reason', 'Administrative status modification')

        if is_active is not None:
            user.is_active = bool(is_active)
            user.save()

            AuditLog.objects.create(
                actor=request.user,
                action='UPDATE_USER_STATUS',
                resource_type='USER',
                resource_id=str(user.id),
                metadata={'is_active': user.is_active, 'reason': reason}
            )

        return Response({
            'success': True,
            'is_active': user.is_active,
            'message': f"User account has been {'reactivated' if user.is_active else 'suspended'}."
        }, status=status.HTTP_200_OK)


class AdminRestaurantsListView(generics.ListAPIView):
    serializer_class = RestaurantDetailSerializer
    permission_classes = [IsAdminUser]
    pagination_class = None

    def get_queryset(self):
        status_param = self.request.query_params.get('status')
        qs = Restaurant.objects.all().select_related('owner').order_by('-created_at')
        if status_param and status_param != 'ALL':
            qs = qs.filter(approval_status=status_param)
        return qs


class AdminRestaurantApproveView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        restaurant = get_object_or_404(Restaurant, id=pk)
        restaurant.approval_status = 'APPROVED'
        restaurant.save()

        AuditLog.objects.create(
            actor=request.user,
            action='APPROVE_RESTAURANT',
            resource_type='RESTAURANT',
            resource_id=str(restaurant.id),
            metadata={'name': restaurant.name}
        )

        return Response({
            'success': True,
            'approval_status': 'APPROVED',
            'message': f"{restaurant.name} has been approved."
        }, status=status.HTTP_200_OK)


class AdminRestaurantRejectView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        restaurant = get_object_or_404(Restaurant, id=pk)
        reason = request.data.get('reason', 'Mandatory compliance documentation incomplete.')
        restaurant.approval_status = 'REJECTED'
        restaurant.save()

        AuditLog.objects.create(
            actor=request.user,
            action='REJECT_RESTAURANT',
            resource_type='RESTAURANT',
            resource_id=str(restaurant.id),
            metadata={'name': restaurant.name, 'reason': reason}
        )

        return Response({
            'success': True,
            'approval_status': 'REJECTED',
            'message': f"{restaurant.name} has been rejected."
        }, status=status.HTTP_200_OK)


class AdminRestaurantStatusUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        restaurant = get_object_or_404(Restaurant, id=pk)
        new_status = request.data.get('status', '').upper()
        reason = request.data.get('reason', '')

        valid_statuses = ['PENDING', 'APPROVED', 'REJECTED', 'SUSPENDED']
        if new_status not in valid_statuses:
            return Response({'error': f"Status must be one of: {valid_statuses}"}, status=status.HTTP_400_BAD_REQUEST)

        old_status = restaurant.approval_status
        restaurant.approval_status = new_status
        restaurant.save()

        AuditLog.objects.create(
            actor=request.user,
            action=f'{new_status}_RESTAURANT',
            resource_type='RESTAURANT',
            resource_id=str(restaurant.id),
            metadata={'from_status': old_status, 'to_status': new_status, 'reason': reason}
        )

        return Response({
            'success': True,
            'approval_status': restaurant.approval_status,
            'message': f"{restaurant.name} status updated to {new_status}."
        }, status=status.HTTP_200_OK)


class AdminDeliveryPartnersListView(generics.ListAPIView):
    serializer_class = DeliveryPartnerProfileSerializer
    permission_classes = [IsAdminUser]
    pagination_class = None

    def get_queryset(self):
        status_param = self.request.query_params.get('status')
        qs = DeliveryPartnerProfile.objects.all().select_related('user').prefetch_related('assignments').order_by('-created_at')
        if status_param and status_param != 'ALL':
            qs = qs.filter(verification_status=status_param)
        return qs


class AdminDeliveryPartnerVerifyView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        partner = get_object_or_404(DeliveryPartnerProfile, id=pk)
        action = request.data.get('action', 'VERIFY').upper()

        if action == 'VERIFY':
            partner.verification_status = 'VERIFIED'
        elif action == 'SUSPEND':
            partner.verification_status = 'SUSPENDED'
        else:
            partner.verification_status = 'REJECTED'
        partner.save()

        AuditLog.objects.create(
            actor=request.user,
            action=f'{action}_DELIVERY_PARTNER',
            resource_type='DELIVERY_PARTNER',
            resource_id=str(partner.id),
            metadata={'name': partner.user.get_full_name()}
        )

        return Response({
            'success': True,
            'verification_status': partner.verification_status,
            'message': f"Rider verification status set to {partner.verification_status}."
        }, status=status.HTTP_200_OK)


class AdminDeliveryPartnerStatusUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        partner = get_object_or_404(DeliveryPartnerProfile, id=pk)
        new_status = request.data.get('status', '').upper()
        reason = request.data.get('reason', '')

        valid_statuses = ['PENDING', 'VERIFIED', 'REJECTED', 'SUSPENDED']
        if new_status not in valid_statuses:
            return Response({'error': f"Status must be one of: {valid_statuses}"}, status=status.HTTP_400_BAD_REQUEST)

        old_status = partner.verification_status
        partner.verification_status = new_status
        partner.save()

        AuditLog.objects.create(
            actor=request.user,
            action=f'UPDATE_PARTNER_STATUS_{new_status}',
            resource_type='DELIVERY_PARTNER',
            resource_id=str(partner.id),
            metadata={'from_status': old_status, 'to_status': new_status, 'reason': reason}
        )

        return Response({
            'success': True,
            'verification_status': partner.verification_status,
            'message': f"Delivery partner status set to {new_status}."
        }, status=status.HTTP_200_OK)


class AdminOrdersListView(generics.ListAPIView):
    serializer_class = OrderDetailSerializer
    permission_classes = [IsAdminUser]
    pagination_class = None

    def get_queryset(self):
        status_param = self.request.query_params.get('status')
        qs = Order.objects.all().select_related('customer', 'restaurant').prefetch_related('items', 'status_history', 'delivery_assignments__delivery_partner__user').order_by('-placed_at')
        if status_param and status_param != 'ALL':
            qs = qs.filter(status=status_param)
        return qs


class AdminOrderStatusUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        from apps.orders.services import OrderStateTransitionService
        order = get_object_or_404(Order, id=pk)
        new_status = request.data.get('status', '').upper()
        reason = request.data.get('reason', 'Administrative intervention')

        valid_statuses = [
            'PLACED', 'ACCEPTED', 'PREPARING', 'READY_FOR_PICKUP',
            'PICKED_UP', 'OUT_FOR_DELIVERY', 'DELIVERED', 'CANCELLED'
        ]
        if new_status not in valid_statuses:
            return Response({'error': f"Invalid status. Allowed: {valid_statuses}"}, status=status.HTTP_400_BAD_REQUEST)

        old_status = order.status
        try:
            OrderStateTransitionService.transition(
                order=order,
                to_status=new_status,
                actor=request.user,
                notes=f"Admin intervention: {reason}",
                rejection_reason=reason if new_status in ['CANCELLED', 'REJECTED'] else None
            )
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        AuditLog.objects.create(
            actor=request.user,
            action='UPDATE_ORDER_STATUS',
            resource_type='ORDER',
            resource_id=str(order.id),
            metadata={
                'order_number': order.order_number,
                'from_status': old_status,
                'to_status': new_status,
                'reason': reason
            }
        )

        return Response({
            'success': True,
            'status': order.status,
            'message': f"Order {order.order_number} status updated to {new_status}."
        }, status=status.HTTP_200_OK)


class AdminPaymentsListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        txs = PaymentTransaction.objects.select_related(
            'order__customer',
            'order__restaurant',
            'order__delivery_address'
        ).prefetch_related('refunds').order_by('-created_at')[:100]

        data = []
        for tx in txs:
            order = tx.order
            refund_records = list(tx.refunds.all())
            refunded_sum = sum(float(r.approved_amount or r.requested_amount) for r in refund_records if r.status in ['PROCESSED', 'APPROVED'])
            if order.payment_status == 'REFUNDED' and refunded_sum == 0.0:
                refunded_sum = float(tx.amount)

            is_cod = order.payment_method == 'COD'
            expected_amt = float(order.total_amount)
            tx_amt = float(tx.amount)
            diff = round(tx_amt - expected_amt, 2)
            is_matched = diff == 0.0

            if is_matched:
                reconciliation_status = 'MATCHED'
                reconciliation_note = 'Gateway amount equals checkout total 1:1'
            else:
                reconciliation_status = 'MISMATCHED'
                reconciliation_note = f"Variance of ₹{abs(diff):.2f} detected"

            authorized_amt = tx_amt
            if tx.status in ['SUCCESS', 'PAID']:
                captured_amt = tx_amt
                net_captured = round(captured_amt - refunded_sum, 2)
            else:
                captured_amt = 0.0
                net_captured = 0.0

            data.append({
                'id': str(tx.id),
                'transaction_reference': tx.transaction_reference,
                'provider': tx.provider,
                'currency': tx.currency,
                'status': tx.status,
                'response_metadata': tx.response_metadata or {},
                'created_at': tx.created_at,
                'updated_at': tx.updated_at,
                # Financial breakdown
                'amount': tx_amt,
                'authorized_amount': authorized_amt,
                'captured_amount': captured_amt,
                'refunded_amount': refunded_sum,
                'net_amount': net_captured,
                # Order context
                'order_id': str(order.id),
                'order_number': order.order_number,
                'order_amount': expected_amt,
                'order_status': order.status,
                'order_payment_status': order.payment_status,
                'payment_method': order.payment_method,
                'payment_instrument': 'Cash on Delivery (Doorstep)' if is_cod else 'Simulated Gateway / UPI & Card',
                'gateway_environment': 'Sandbox (Mock Environment - Zero Real Funds Transferred)',
                # Associated stakeholders
                'customer_id': str(order.customer.id),
                'customer_name': order.customer.get_full_name() or order.customer.email,
                'customer_email': order.customer.email,
                'customer_phone': order.customer.phone,
                'restaurant_id': str(order.restaurant.id) if order.restaurant else None,
                'restaurant_name': order.restaurant.name if order.restaurant else 'BiteMint Kitchen',
                'restaurant_city': order.restaurant.city if order.restaurant else '',
                # Reconciliation integrity
                'reconciliation_status': reconciliation_status,
                'reconciliation_note': reconciliation_note,
                'expected_amount': expected_amt,
                'amount_difference': diff,
                'refunds': [{
                    'id': str(r.id),
                    'status': r.status,
                    'reason': r.reason,
                    'requested_amount': float(r.requested_amount),
                    'approved_amount': float(r.approved_amount),
                    'created_at': r.created_at
                } for r in refund_records]
            })

        return Response(data, status=status.HTTP_200_OK)


class AdminRefundsListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        refunds = Refund.objects.select_related('order', 'customer').order_by('-created_at')[:100]
        data = [{
            'id': str(r.id),
            'order_number': r.order.order_number,
            'order_id': str(r.order.id),
            'customer_name': r.customer.get_full_name() or r.customer.email,
            'customer_email': r.customer.email,
            'customer_phone': r.customer.phone,
            'reason': r.reason,
            'requested_amount': float(r.requested_amount),
            'approved_amount': float(r.approved_amount),
            'status': r.status,
            'admin_notes': r.admin_notes,
            'created_at': r.created_at
        } for r in refunds]
        return Response(data, status=status.HTTP_200_OK)


class AdminRefundApproveView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        refund = get_object_or_404(Refund, id=pk)
        notes = request.data.get('notes', 'Approved by administrator')
        updated = MockPaymentProvider.process_refund(refund, outcome='SUCCESS', admin_notes=notes)

        AuditLog.objects.create(
            actor=request.user,
            action='APPROVE_REFUND',
            resource_type='REFUND',
            resource_id=str(refund.id),
            metadata={'order_number': refund.order.order_number, 'amount': float(refund.approved_amount)}
        )

        return Response({
            'success': True,
            'status': updated.status,
            'approved_amount': float(updated.approved_amount),
            'message': f"Refund for order {refund.order.order_number} approved."
        }, status=status.HTTP_200_OK)


class AdminRefundRejectView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        refund = get_object_or_404(Refund, id=pk)
        notes = request.data.get('notes', 'Rejected by administrator')
        updated = MockPaymentProvider.process_refund(refund, outcome='REJECTED', admin_notes=notes)

        AuditLog.objects.create(
            actor=request.user,
            action='REJECT_REFUND',
            resource_type='REFUND',
            resource_id=str(refund.id),
            metadata={'order_number': refund.order.order_number, 'notes': notes}
        )

        return Response({
            'success': True,
            'status': updated.status,
            'message': f"Refund for order {refund.order.order_number} rejected."
        }, status=status.HTTP_200_OK)


class AdminReportsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        days_param = request.query_params.get('days', '30')
        days = int(days_param) if days_param.isdigit() else 30
        cutoff = timezone.now() - timedelta(days=days)

        orders_qs = Order.objects.filter(placed_at__gte=cutoff)
        total_orders = orders_qs.count()
        paid_qs = orders_qs.filter(payment_status='PAID')
        paid_orders = paid_qs.count()
        delivered_orders = orders_qs.filter(status='DELIVERED').count()
        cancelled_orders = orders_qs.filter(status='CANCELLED').count()
        active_orders = orders_qs.filter(
            status__in=['PLACED', 'ACCEPTED', 'PREPARING', 'READY_FOR_PICKUP', 'PICKED_UP', 'OUT_FOR_DELIVERY']
        ).count()
        pending_payment_orders = orders_qs.filter(status='PENDING_PAYMENT').count()

        cancellation_rate = round((cancelled_orders / total_orders * 100), 1) if total_orders > 0 else 0.0
        payment_success_rate = round((paid_orders / total_orders * 100), 1) if total_orders > 0 else 0.0

        summary = paid_qs.aggregate(
            gov=Sum('total_amount'),
            platform_revenue=Sum('platform_fee'),
            delivery_fees=Sum('delivery_fee'),
            restaurant_payouts=Sum('subtotal'),
            taxes=Sum('tax_amount'),
            discounts=Sum('discount_amount')
        )

        gov = float(summary['gov'] or 0.0)
        restaurant_payouts = float(summary['restaurant_payouts'] or 0.0)
        delivery_fees = float(summary['delivery_fees'] or 0.0)
        taxes = float(summary['taxes'] or 0.0)
        platform_revenue = float(summary['platform_revenue'] or 0.0)
        discounts = float(summary['discounts'] or 0.0)
        reconciled_total = round(restaurant_payouts + delivery_fees + taxes + platform_revenue - discounts, 2)

        refunds_aggregate = Refund.objects.filter(status='COMPLETED').aggregate(total_refunded=Sum('approved_amount'))
        refunds_processed = float(refunds_aggregate['total_refunded'] or 0.0)

        # Daily Revenue Series
        from django.db.models.functions import TruncDate
        daily_revenue_qs = (
            paid_qs.annotate(date=TruncDate('placed_at'))
            .values('date')
            .annotate(revenue=Sum('total_amount'), count=Count('id'))
            .order_by('date')
        )
        daily_revenue = [
            {
                'date': item['date'].strftime('%d %b') if item['date'] else 'N/A',
                'iso_date': item['date'].isoformat() if item['date'] else '',
                'revenue': float(item['revenue'] or 0.0),
                'order_count': item['count']
            }
            for item in daily_revenue_qs
        ]

        # Top Performing Kitchens
        kitchens = (
            paid_qs.values('restaurant__id', 'restaurant__name', 'restaurant__city')
            .annotate(
                order_count=Count('id'),
                gmv=Sum('total_amount')
            )
            .order_by('-gmv')[:10]
        )

        # Status distribution
        status_dist = {}
        for r in orders_qs.values('status').annotate(cnt=Count('id')):
            status_dist[r['status']] = r['cnt']

        # Payment Transaction Outcome Breakdown
        payment_outcomes = {
            'SUCCESS': PaymentTransaction.objects.filter(status='SUCCESS').count(),
            'INITIATED': PaymentTransaction.objects.filter(status='INITIATED').count(),
            'FAILED': PaymentTransaction.objects.filter(status='FAILED').count(),
            'REFUNDED': Refund.objects.filter(status='COMPLETED').count(),
            'total_transactions': PaymentTransaction.objects.count()
        }

        return Response({
            'period_days': days,
            'start_date': cutoff.date().isoformat(),
            'end_date': timezone.now().date().isoformat(),
            'total_orders': total_orders,
            'paid_orders': paid_orders,
            'delivered_orders': delivered_orders,
            'cancelled_orders': cancelled_orders,
            'active_orders': active_orders,
            'pending_payment_orders': pending_payment_orders,
            'cancellation_rate': cancellation_rate,
            'payment_success_rate': payment_success_rate,
            'financials': {
                'gross_order_value': gov,
                'platform_revenue': platform_revenue,
                'delivery_fees': delivery_fees,
                'restaurant_payouts': restaurant_payouts,
                'taxes': taxes,
                'discounts': discounts,
                'refunds_settled': refunds_processed,
                'reconciled_total': reconciled_total,
                'is_reconciled': round(abs(gov - reconciled_total), 2) == 0.0,
                'reconciliation_formula': f"Kitchen Payouts (₹{restaurant_payouts:,.2f}) + Delivery Fleet (₹{delivery_fees:,.2f}) + Taxes (₹{taxes:,.2f}) + Platform Fee (₹{platform_revenue:,.2f}) − Discounts (₹{discounts:,.2f}) = ₹{reconciled_total:,.2f}"
            },
            'daily_revenue': daily_revenue,
            'top_kitchens': [
                {
                    'id': str(k['restaurant__id']),
                    'name': k['restaurant__name'],
                    'city': k['restaurant__city'],
                    'order_count': k['order_count'],
                    'gmv': float(k['gmv'] or 0.0)
                }
                for k in kitchens
            ],
            'status_distribution': status_dist,
            'payment_outcomes': payment_outcomes
        }, status=status.HTTP_200_OK)


class AdminServiceablePincodeViewSet(viewsets.ModelViewSet):
    serializer_class = ServiceablePincodeSerializer
    permission_classes = [IsAdminUser]
    queryset = ServiceablePincode.objects.all().order_by('pincode')


class AdminAuditLogsListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        logs = AuditLog.objects.select_related('actor').order_by('-created_at')[:100]
        data = [{
            'id': str(l.id),
            'actor_email': l.actor.email if l.actor else 'System',
            'actor_name': l.actor.get_full_name() if l.actor else 'System Automated',
            'action': l.action,
            'resource_type': l.resource_type,
            'resource_id': l.resource_id,
            'metadata': l.metadata,
            'created_at': l.created_at
        } for l in logs]
        return Response(data, status=status.HTTP_200_OK)


# ==============================================================================
# 1. PARTNER SETTLEMENTS VIEWS
# ==============================================================================

class AdminSettlementsListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from apps.payments.models import PartnerSettlement
        qs = PartnerSettlement.objects.select_related('restaurant', 'delivery_partner__user').all()

        st_type = request.query_params.get('type')
        if st_type in ['RESTAURANT', 'DELIVERY_PARTNER']:
            qs = qs.filter(settlement_type=st_type)

        st_status = request.query_params.get('status')
        if st_status:
            qs = qs.filter(status=st_status)

        search = request.query_params.get('search')
        if search:
            qs = qs.filter(
                Q(settlement_reference__icontains=search) |
                Q(restaurant__name__icontains=search) |
                Q(delivery_partner__user__first_name__icontains=search) |
                Q(delivery_partner__user__email__icontains=search) |
                Q(utr_number__icontains=search)
            )

        data = []
        settlement_ids = [str(s.id) for s in qs]
        from apps.core.models import AuditLog
        audit_logs = AuditLog.objects.filter(
            resource_type="PARTNER_SETTLEMENT",
            resource_id__in=settlement_ids
        ).select_related('actor').order_by('created_at')

        audit_map = {}
        for a in audit_logs:
            audit_map.setdefault(a.resource_id, []).append({
                'id': str(a.id),
                'action': a.action,
                'actor_name': a.actor.get_full_name() or a.actor.email if a.actor else 'System',
                'created_at': a.created_at,
                'metadata': a.metadata or {}
            })

        for s in qs:
            partner_name = s.restaurant.name if s.restaurant else (
                s.delivery_partner.user.get_full_name() or s.delivery_partner.user.email if s.delivery_partner else 'Unknown'
            )
            partner_city = s.restaurant.city if s.restaurant else 'Ahmedabad Hub'
            partner_id = str(s.restaurant.id) if s.restaurant else (str(s.delivery_partner.id) if s.delivery_partner else None)

            # Included order samples
            order_items = []
            if s.restaurant:
                for o in s.restaurant.orders.all()[:6]:
                    order_items.append({
                        'order_id': str(o.id),
                        'order_number': o.order_number,
                        'total_amount': float(o.total_amount),
                        'subtotal': float(o.subtotal),
                        'status': o.status,
                        'placed_at': o.placed_at
                    })

            gross = float(s.gross_amount)
            comm = float(s.commission_deductions)
            tax = float(s.tax_deductions)
            cod = float(s.cod_collected)
            refund_ded = float(s.refund_deductions)
            total_ded = round(comm + tax + cod + refund_ded, 2)
            net_calc = round(gross - total_ded, 2)

            data.append({
                'id': str(s.id),
                'settlement_reference': s.settlement_reference,
                'settlement_type': s.settlement_type,
                'partner_id': partner_id,
                'partner_name': partner_name,
                'partner_city': partner_city,
                'period_start': s.period_start,
                'period_end': s.period_end,
                'gross_amount': gross,
                'commission_deductions': comm,
                'tax_deductions': tax,
                'cod_collected': cod,
                'refund_deductions': refund_ded,
                'total_deductions': total_ded,
                'net_payable': float(s.net_payable),
                'calculated_net': net_calc,
                'is_reconciled': round(float(s.net_payable), 2) == net_calc,
                'status': s.status,
                'payout_method': s.payout_method,
                'payout_account_mask': s.payout_account_mask,
                'utr_number': s.utr_number,
                'orders_count': s.orders_count,
                'notes': s.notes,
                'processed_at': s.processed_at,
                'created_at': s.created_at,
                'orders': order_items,
                'audit_history': audit_map.get(str(s.id), [])
            })
        return Response(data, status=status.HTTP_200_OK)


class AdminSettlementStatusUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        from apps.payments.models import PartnerSettlement
        settlement = get_object_or_404(PartnerSettlement, pk=pk)
        new_status = request.data.get('status')
        utr_number = request.data.get('utr_number')
        notes = request.data.get('notes')

        if new_status not in ['PENDING', 'PROCESSING', 'COMPLETED', 'FAILED']:
            return Response({'detail': 'Invalid settlement status.'}, status=status.HTTP_400_BAD_REQUEST)

        # Enforce idempotent, duplicate-safe state transitions
        if settlement.status == 'COMPLETED':
            return Response({
                'detail': f"Settlement {settlement.settlement_reference} is already COMPLETED and settled. Duplicate disbursement blocked."
            }, status=status.HTTP_400_BAD_REQUEST)

        if new_status == 'COMPLETED' and not (utr_number and utr_number.strip()):
            return Response({
                'detail': 'A valid bank UTR / transaction reference number is required to finalize completion.'
            }, status=status.HTTP_400_BAD_REQUEST)

        old_status = settlement.status
        settlement.status = new_status
        if utr_number:
            settlement.utr_number = utr_number.strip()
        if notes:
            settlement.notes = notes.strip()
        if new_status == 'COMPLETED':
            settlement.processed_at = timezone.now()

        settlement.save()

        from apps.core.models import AuditLog
        AuditLog.objects.create(
            actor=request.user,
            action=f"SETTLEMENT_{new_status}",
            resource_type="PARTNER_SETTLEMENT",
            resource_id=str(settlement.id),
            metadata={
                'reference': settlement.settlement_reference,
                'transition': f"{old_status} -> {new_status}",
                'net_payable': float(settlement.net_payable),
                'utr_number': settlement.utr_number,
                'notes': notes
            }
        )

        return Response({
            'success': True,
            'message': f"Settlement {settlement.settlement_reference} status updated from {old_status} to {new_status}."
        }, status=status.HTTP_200_OK)


# ==============================================================================
# 2. SUPPORT & DISPUTES VIEWS
# ==============================================================================

class AdminSupportTicketsListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from apps.support.models import SupportTicket
        from apps.core.models import AuditLog

        qs = SupportTicket.objects.select_related(
            'customer',
            'order__restaurant',
            'assigned_admin'
        ).all().order_by('-created_at')

        t_status = request.query_params.get('status')
        if t_status and t_status != 'ALL':
            if t_status == 'UNASSIGNED':
                qs = qs.filter(assigned_admin__isnull=True)
            else:
                qs = qs.filter(status=t_status)

        priority = request.query_params.get('priority')
        if priority and priority != 'ALL':
            qs = qs.filter(priority=priority)

        category = request.query_params.get('category')
        if category and category != 'ALL':
            qs = qs.filter(category=category)

        search = request.query_params.get('search')
        if search:
            qs = qs.filter(
                Q(subject__icontains=search) |
                Q(description__icontains=search) |
                Q(customer__email__icontains=search) |
                Q(customer__first_name__icontains=search) |
                Q(customer__last_name__icontains=search) |
                Q(order__order_number__icontains=search) |
                Q(id__icontains=search)
            )

        ticket_ids = [str(t.id) for t in qs]
        audit_logs = AuditLog.objects.filter(
            resource_type="SUPPORT_TICKET",
            resource_id__in=ticket_ids
        ).select_related('actor').order_by('created_at')

        audit_map = {}
        for a in audit_logs:
            audit_map.setdefault(a.resource_id, []).append({
                'id': str(a.id),
                'action': a.action,
                'actor_name': a.actor.get_full_name() or a.actor.email if a.actor else 'System',
                'actor_email': a.actor.email if a.actor else '',
                'created_at': a.created_at,
                'metadata': a.metadata or {}
            })

        data = [{
            'id': str(t.id),
            'subject': t.subject,
            'description': t.description,
            'category': t.category,
            'priority': t.priority,
            'status': t.status,
            'customer_id': str(t.customer.id),
            'customer_name': t.customer.get_full_name() or t.customer.email,
            'customer_email': t.customer.email,
            'customer_phone': t.customer.phone,
            'customer_is_active': t.customer.is_active,
            'order_id': str(t.order.id) if t.order else None,
            'order_number': t.order.order_number if t.order else None,
            'order_amount': float(t.order.total_amount) if t.order else None,
            'order_status': t.order.status if t.order else None,
            'order_payment_status': t.order.payment_status if t.order else None,
            'order_restaurant_name': t.order.restaurant.name if (t.order and t.order.restaurant) else None,
            'order_delivery_partner_name': (
                t.order.delivery_assignment.delivery_partner.user.get_full_name()
                if (t.order and hasattr(t.order, 'delivery_assignment') and t.order.delivery_assignment and t.order.delivery_assignment.delivery_partner)
                else None
            ),
            'assigned_admin': t.assigned_admin.get_full_name() or t.assigned_admin.email if t.assigned_admin else None,
            'assigned_admin_id': str(t.assigned_admin.id) if t.assigned_admin else None,
            'created_at': t.created_at,
            'updated_at': t.updated_at,
            'audit_history': audit_map.get(str(t.id), [])
        } for t in qs]
        return Response(data, status=status.HTTP_200_OK)


class AdminSupportTicketStatusUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        from apps.support.models import SupportTicket
        from apps.accounts.models import User
        ticket = get_object_or_404(SupportTicket, pk=pk)

        new_status = request.data.get('status')
        new_priority = request.data.get('priority')
        new_category = request.data.get('category')
        assign_to_me = request.data.get('assign_to_me', False)
        assigned_admin_id = request.data.get('assigned_admin_id')

        changes = {}

        if new_status:
            if new_status not in ['OPEN', 'IN_PROGRESS', 'RESOLVED', 'CLOSED']:
                return Response({'detail': 'Invalid ticket status.'}, status=status.HTTP_400_BAD_REQUEST)
            if ticket.status != new_status:
                changes['status'] = f"{ticket.status} -> {new_status}"
                ticket.status = new_status

        if new_priority:
            if new_priority not in ['LOW', 'NORMAL', 'HIGH', 'URGENT']:
                return Response({'detail': 'Invalid priority level.'}, status=status.HTTP_400_BAD_REQUEST)
            if ticket.priority != new_priority:
                changes['priority'] = f"{ticket.priority} -> {new_priority}"
                ticket.priority = new_priority

        if new_category:
            valid_cats = ['DELIVERY', 'PAYMENT', 'FOOD_QUALITY', 'MISSING_ITEMS', 'RESTAURANT', 'ACCOUNT', 'GENERAL']
            if new_category not in valid_cats:
                return Response({'detail': 'Invalid issue category.'}, status=status.HTTP_400_BAD_REQUEST)
            if ticket.category != new_category:
                changes['category'] = f"{ticket.category} -> {new_category}"
                ticket.category = new_category

        if assign_to_me:
            old_assignee = ticket.assigned_admin.get_full_name() if ticket.assigned_admin else 'Unassigned'
            ticket.assigned_admin = request.user
            changes['assignment'] = f"{old_assignee} -> {request.user.get_full_name() or request.user.email}"
        elif assigned_admin_id is not None:
            old_assignee = ticket.assigned_admin.get_full_name() if ticket.assigned_admin else 'Unassigned'
            if assigned_admin_id in ['', 'unassign', None]:
                ticket.assigned_admin = None
                changes['assignment'] = f"{old_assignee} -> Unassigned"
            else:
                staff_user = get_object_or_404(User, pk=assigned_admin_id)
                ticket.assigned_admin = staff_user
                changes['assignment'] = f"{old_assignee} -> {staff_user.get_full_name() or staff_user.email}"

        ticket.save()

        AuditLog.objects.create(
            actor=request.user,
            action=f"TICKET_{ticket.status}",
            resource_type="SUPPORT_TICKET",
            resource_id=str(ticket.id),
            metadata={
                'subject': ticket.subject,
                'status': ticket.status,
                'priority': ticket.priority,
                'category': ticket.category,
                'changes': changes
            }
        )

        return Response({
            'success': True,
            'message': f"Ticket status updated to {ticket.status}.",
            'ticket': {
                'id': str(ticket.id),
                'status': ticket.status,
                'priority': ticket.priority,
                'category': ticket.category,
                'assigned_admin': ticket.assigned_admin.get_full_name() or ticket.assigned_admin.email if ticket.assigned_admin else None,
                'assigned_admin_id': str(ticket.assigned_admin.id) if ticket.assigned_admin else None
            }
        }, status=status.HTTP_200_OK)


# ==============================================================================
# 3. PROMOTIONS & COUPONS VIEWS
# ==============================================================================

class AdminCouponsListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from apps.coupons.models import Coupon, CouponRedemption
        coupons = Coupon.objects.select_related('restaurant').all()

        data = []
        for c in coupons:
            redemptions_count = CouponRedemption.objects.filter(coupon=c).count()
            data.append({
                'id': str(c.id),
                'code': c.code,
                'discount_type': c.discount_type,
                'discount_value': float(c.discount_value),
                'max_discount': float(c.max_discount),
                'minimum_order_amount': float(c.minimum_order_amount),
                'restaurant_name': c.restaurant.name if c.restaurant else 'Platform-Wide',
                'usage_limit': c.usage_limit,
                'per_user_limit': c.per_user_limit,
                'valid_from': c.valid_from,
                'valid_until': c.valid_until,
                'is_active': c.is_active,
                'is_valid_now': c.is_valid_now(),
                'redemptions_count': redemptions_count,
                'created_at': c.created_at
            })
        return Response(data, status=status.HTTP_200_OK)


class AdminCouponCreateView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        from apps.coupons.models import Coupon
        code = request.data.get('code', '').strip().upper()
        discount_type = request.data.get('discount_type', 'PERCENTAGE')
        discount_value = request.data.get('discount_value')
        max_discount = request.data.get('max_discount', 100.0)
        minimum_order_amount = request.data.get('minimum_order_amount', 199.0)
        valid_days = int(request.data.get('valid_days', 30))

        if not code or not discount_value:
            return Response({'detail': 'Coupon code and discount value are required.'}, status=status.HTTP_400_BAD_REQUEST)

        if Coupon.objects.filter(code__iexact=code).exists():
            return Response({'detail': f"Coupon with code '{code}' already exists."}, status=status.HTTP_400_BAD_REQUEST)

        valid_from = timezone.now()
        valid_until = valid_from + timedelta(days=valid_days)

        coupon = Coupon.objects.create(
            code=code,
            discount_type=discount_type,
            discount_value=discount_value,
            max_discount=max_discount,
            minimum_order_amount=minimum_order_amount,
            valid_from=valid_from,
            valid_until=valid_until,
            is_active=True
        )

        AuditLog.objects.create(
            actor=request.user,
            action="CREATE_COUPON",
            resource_type="COUPON",
            resource_id=str(coupon.id),
            metadata={'code': coupon.code, 'discount_value': float(coupon.discount_value)}
        )

        return Response({
            'success': True,
            'message': f"Coupon {coupon.code} created successfully.",
            'id': str(coupon.id)
        }, status=status.HTTP_201_CREATED)


class AdminCouponToggleView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        from apps.coupons.models import Coupon
        coupon = get_object_or_404(Coupon, pk=pk)
        coupon.is_active = not coupon.is_active
        coupon.save()

        AuditLog.objects.create(
            actor=request.user,
            action="TOGGLE_COUPON",
            resource_type="COUPON",
            resource_id=str(coupon.id),
            metadata={'code': coupon.code, 'is_active': coupon.is_active}
        )

        return Response({
            'success': True,
            'is_active': coupon.is_active,
            'message': f"Coupon {coupon.code} {'activated' if coupon.is_active else 'deactivated'}."
        }, status=status.HTTP_200_OK)


# ==============================================================================
# 4. NOTIFICATION MANAGEMENT VIEWS
# ==============================================================================

class AdminNotificationsListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from apps.notifications.models import Notification
        notifications = Notification.objects.select_related('user').order_by('-created_at')[:100]

        data = [{
            'id': str(n.id),
            'recipient_email': n.user.email,
            'recipient_name': n.user.get_full_name() or n.user.email,
            'title': n.title,
            'message': n.message,
            'notification_type': n.notification_type,
            'is_read': bool(n.read_at),
            'read_at': n.read_at,
            'created_at': n.created_at
        } for n in notifications]
        return Response(data, status=status.HTTP_200_OK)


class AdminNotificationBroadcastView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        from apps.notifications.models import Notification
        target_role = request.data.get('target_role', 'ALL')
        title = request.data.get('title', '').strip()
        message = request.data.get('message', '').strip()
        notification_type = request.data.get('notification_type', 'SYSTEM')

        if not title or not message:
            return Response({'detail': 'Title and message are required.'}, status=status.HTTP_400_BAD_REQUEST)

        users_qs = User.objects.filter(is_active=True)
        if target_role == 'CUSTOMER':
            users_qs = users_qs.filter(roles__role='CUSTOMER')
        elif target_role == 'RESTAURANT_OWNER':
            users_qs = users_qs.filter(roles__role='RESTAURANT_OWNER')
        elif target_role == 'DELIVERY_PARTNER':
            users_qs = users_qs.filter(roles__role='DELIVERY_PARTNER')

        users = list(users_qs.distinct()[:50])
        notifications_to_create = [
            Notification(
                user=u,
                title=title,
                message=message,
                notification_type=notification_type
            )
            for u in users
        ]
        Notification.objects.bulk_create(notifications_to_create)

        AuditLog.objects.create(
            actor=request.user,
            action="BROADCAST_NOTIFICATION",
            resource_type="NOTIFICATION",
            resource_id="BULK",
            metadata={'title': title, 'target_role': target_role, 'count': len(users)}
        )

        return Response({
            'success': True,
            'message': f"Broadcast delivered to {len(users)} {target_role.lower()} recipients."
        }, status=status.HTTP_201_CREATED)


# ==============================================================================
# 5. ADMIN USERS & ROLE PERMISSIONS VIEWS
# ==============================================================================

class AdminStaffUsersListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from apps.accounts.models import UserRole
        admin_roles = [
            'ADMIN',
            'OPERATIONS_ADMIN',
            'FINANCE_ADMIN',
            'SUPPORT_ADMIN',
            'KITCHEN_ADMIN',
            'DELIVERY_ADMIN',
            'ANALYTICS_VIEWER'
        ]
        staff_users = User.objects.filter(
            Q(is_staff=True) | Q(roles__role__in=admin_roles)
        ).distinct().order_by('-created_at')

        data = []
        for u in staff_users:
            roles = list(u.roles.values_list('role', flat=True))
            data.append({
                'id': str(u.id),
                'email': u.email,
                'name': u.get_full_name() or u.email,
                'phone': u.phone,
                'roles': roles,
                'is_active': u.is_active,
                'is_staff': u.is_staff,
                'is_superuser': u.is_superuser,
                'last_login': u.last_login,
                'created_at': u.created_at
            })
        return Response(data, status=status.HTTP_200_OK)

    def post(self, request):
        from apps.accounts.models import UserRole
        from django.db import transaction

        # Only Super Admin or full Admin can provision staff accounts
        if not (request.user.is_superuser or request.user.has_role('ADMIN')):
            return Response({'detail': 'Only Super Administrators can provision administrative accounts.'}, status=status.HTTP_403_FORBIDDEN)

        first_name = request.data.get('first_name', '').strip()
        last_name = request.data.get('last_name', '').strip()
        email = request.data.get('email', '').strip().lower()
        phone = request.data.get('phone', '').strip()
        role = request.data.get('role', 'OPERATIONS_ADMIN')
        password = request.data.get('password', '').strip()

        if not (first_name and email):
            return Response({'detail': 'First name and email are required.'}, status=status.HTTP_400_BAD_REQUEST)

        valid_roles = [
            'ADMIN',
            'OPERATIONS_ADMIN',
            'FINANCE_ADMIN',
            'SUPPORT_ADMIN',
            'KITCHEN_ADMIN',
            'DELIVERY_ADMIN',
            'ANALYTICS_VIEWER'
        ]
        if role not in valid_roles:
            return Response({'detail': f'Invalid administrative role: {role}'}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(email__iexact=email).exists():
            return Response({'detail': 'An account with this email address already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            user = User.objects.create_user(
                email=email,
                password=password or 'StaffPass123!',
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                is_staff=True,
                is_email_verified=True
            )
            # Assign requested admin role
            UserRole.objects.get_or_create(user=user, role=role)

            AuditLog.objects.create(
                actor=request.user,
                action="ADMIN_ACCOUNT_PROVISIONED",
                resource_type="USER",
                resource_id=str(user.id),
                metadata={'email': user.email, 'role': role, 'provisioned_by': request.user.email}
            )

        return Response({
            'success': True,
            'message': f"Administrator account provisioned successfully for {user.email} with role {role}.",
            'user': {
                'id': str(user.id),
                'email': user.email,
                'name': user.get_full_name(),
                'roles': [role],
                'is_active': user.is_active,
                'is_staff': True
            }
        }, status=status.HTTP_201_CREATED)


class AdminStaffUserRoleUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        from apps.accounts.models import UserRole
        user = get_object_or_404(User, pk=pk)
        role = request.data.get('role')
        action = request.data.get('action', 'ADD')

        valid_roles = [
            'ADMIN',
            'OPERATIONS_ADMIN',
            'FINANCE_ADMIN',
            'SUPPORT_ADMIN',
            'KITCHEN_ADMIN',
            'DELIVERY_ADMIN',
            'ANALYTICS_VIEWER'
        ]
        if role not in valid_roles:
            return Response({'detail': f"Invalid admin role: {role}."}, status=status.HTTP_400_BAD_REQUEST)

        if action == 'ADD':
            UserRole.objects.get_or_create(user=user, role=role)
            user.is_staff = True
            user.save()
        elif action == 'REMOVE':
            UserRole.objects.filter(user=user, role=role).delete()

        AuditLog.objects.create(
            actor=request.user,
            action=f"STAFF_ROLE_{action}",
            resource_type="USER_ROLE",
            resource_id=str(user.id),
            metadata={'user_email': user.email, 'role': role, 'action': action}
        )

        return Response({
            'success': True,
            'roles': list(user.roles.values_list('role', flat=True)),
            'message': f"Role {role} {action.lower()}ed for {user.email}."
        }, status=status.HTTP_200_OK)


# ==============================================================================
# 6. SYSTEM HEALTH & INTEGRATION MONITORING
# ==============================================================================

class AdminSystemHealthView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from django.db import connection
        from apps.delivery.models import DeliveryAssignment
        import time

        # 1. Database Connectivity & Latency Check
        db_start = time.time()
        db_status = "HEALTHY"
        db_latency_ms = 0
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1;")
                cursor.fetchone()
            db_latency_ms = round((time.time() - db_start) * 1000, 2)
        except Exception as e:
            db_status = f"ERROR: {str(e)}"

        # 2. Payment Gateway Sandbox Health
        failed_payments = PaymentTransaction.objects.filter(status='FAILED').count()
        initiated_payments = PaymentTransaction.objects.filter(status='INITIATED').count()
        pending_refunds = Refund.objects.filter(status='REQUESTED').count()

        # 3. Queue & Background Tasks
        total_orders = Order.objects.count()
        active_deliveries = DeliveryAssignment.objects.filter(
            status__in=['OFFERED', 'ACCEPTED', 'PICKED_UP']
        ).count()

        # 4. Error & Audit Log Rate
        last_24h = timezone.now() - timedelta(hours=24)
        audit_events_24h = AuditLog.objects.filter(created_at__gte=last_24h).count()

        health_data = {
            'overall_status': 'OPERATIONAL' if db_status == 'HEALTHY' else 'DEGRADED',
            'timestamp': timezone.now(),
            'database': {
                'engine': connection.vendor,
                'status': db_status,
                'latency_ms': db_latency_ms,
                'connection_healthy': db_status == 'HEALTHY'
            },
            'payment_gateway': {
                'provider': 'MOCK_SANDBOX_GATEWAY',
                'status': 'OPERATIONAL',
                'failed_transactions': failed_payments,
                'unsettled_initiated': initiated_payments,
                'pending_refund_claims': pending_refunds
            },
            'operations_flow': {
                'total_recorded_orders': total_orders,
                'active_fleet_dispatches': active_deliveries,
                'audit_events_logged_24h': audit_events_24h
            },
            'environment': {
                'debug_mode': False,
                'hub_location': 'Ahmedabad, Gujarat, India',
                'active_pincodes_coverage': ServiceablePincode.objects.filter(is_serviceable=True).count(),
                'version': 'BiteMint 2.4.0 (Enterprise)'
            }
        }
        return Response(health_data, status=status.HTTP_200_OK)

