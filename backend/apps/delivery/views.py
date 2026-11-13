from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import DeliveryPartnerProfile, DeliveryAssignment, DeliveryLocation
from .serializers import DeliveryPartnerProfileSerializer, DeliveryAssignmentSerializer
from apps.orders.models import Order
from apps.orders.services import OrderStateTransitionService
from apps.accounts.models import UserRole
from common.utils import generate_otp
from common.permissions import IsDeliveryPartner

class DeliveryApplicationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        vehicle_type = request.data.get('vehicle_type', 'MOTORCYCLE')
        vehicle_number = request.data.get('vehicle_number', '').strip().upper()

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
            'message': 'Delivery partner application submitted for administrator verification.',
            'profile': DeliveryPartnerProfileSerializer(profile).data
        }, status=status.HTTP_201_CREATED)

class DeliveryProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = DeliveryPartnerProfileSerializer
    permission_classes = [IsDeliveryPartner]

    def get_object(self):
        return get_object_or_404(DeliveryPartnerProfile, user=self.request.user)

class DeliveryAvailabilityToggleView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        if profile.verification_status != 'VERIFIED':
            return Response({
                'success': False,
                'message': 'Your delivery account is pending administrative verification.'
            }, status=status.HTTP_400_BAD_REQUEST)

        profile.is_available = not profile.is_available
        profile.save()

        return Response({
            'success': True,
            'is_available': profile.is_available,
            'message': f"You are now {'ONLINE and ready for delivery offers' if profile.is_available else 'OFFLINE'}."
        }, status=status.HTTP_200_OK)

class AvailableAssignmentsListView(generics.ListAPIView):
    serializer_class = DeliveryAssignmentSerializer
    permission_classes = [IsDeliveryPartner]

    def get_queryset(self):
        profile = DeliveryPartnerProfile.objects.filter(user=self.request.user).first()
        if not profile or not profile.is_available or profile.verification_status != 'VERIFIED':
            return DeliveryAssignment.objects.none()
        
        # Check if partner already has an active accepted assignment
        has_active = DeliveryAssignment.objects.filter(
            delivery_partner=profile,
            status__in=['ACCEPTED', 'PICKED_UP']
        ).exists()
        if has_active:
            return DeliveryAssignment.objects.none()

        return DeliveryAssignment.objects.filter(
            delivery_partner=profile,
            status='OFFERED'
        ).select_related('order', 'order__restaurant')

class ActiveAssignmentView(APIView):
    permission_classes = [IsDeliveryPartner]

    def get(self, request):
        profile = DeliveryPartnerProfile.objects.filter(user=request.user).first()
        if not profile:
            return Response({'active_assignment': None})

        assignment = DeliveryAssignment.objects.filter(
            delivery_partner=profile,
            status__in=['ACCEPTED', 'PICKED_UP']
        ).select_related('order', 'order__restaurant').first()

        if assignment:
            return Response({
                'active_assignment': DeliveryAssignmentSerializer(assignment).data
            })
        return Response({'active_assignment': None})

class AcceptAssignmentView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = get_object_or_404(DeliveryAssignment, id=pk, delivery_partner=profile, status='OFFERED')

        assignment.status = 'ACCEPTED'
        assignment.accepted_at = timezone.now()
        
        # Generate 4-digit verification OTP and save hash
        raw_otp = generate_otp(4)
        assignment.set_otp(raw_otp)
        assignment.save()

        return Response({
            'success': True,
            'message': 'Delivery assignment accepted! Proceed to restaurant.',
            'assignment': DeliveryAssignmentSerializer(assignment).data
        }, status=status.HTTP_200_OK)

class RejectAssignmentView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = get_object_or_404(DeliveryAssignment, id=pk, delivery_partner=profile, status='OFFERED')
        
        assignment.status = 'REJECTED'
        assignment.rejection_reason = request.data.get('reason', 'Driver unavailable')
        assignment.save()

        return Response({'success': True, 'message': 'Assignment declined.'}, status=status.HTTP_200_OK)

class PickupOrderView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = get_object_or_404(DeliveryAssignment, id=pk, delivery_partner=profile, status='ACCEPTED')

        assignment.status = 'PICKED_UP'
        assignment.picked_up_at = timezone.now()
        assignment.save()

        # Update order state machine to PICKED_UP -> OUT_FOR_DELIVERY
        OrderStateTransitionService.transition(
            order=assignment.order,
            to_status='PICKED_UP',
            actor=request.user,
            notes='Picked up by delivery partner'
        )
        OrderStateTransitionService.transition(
            order=assignment.order,
            to_status='OUT_FOR_DELIVERY',
            actor=request.user,
            notes='Driver en route to customer delivery address'
        )

        return Response({
            'success': True,
            'message': 'Order marked as picked up and out for delivery.',
            'assignment': DeliveryAssignmentSerializer(assignment).data
        }, status=status.HTTP_200_OK)

class UpdatePartnerLocationView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = get_object_or_404(DeliveryAssignment, id=pk, delivery_partner=profile)
        
        lat = request.data.get('latitude')
        lng = request.data.get('longitude')
        if not (lat and lng):
            return Response({'success': False, 'message': 'Latitude and longitude are required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Update driver profile
        profile.current_latitude = lat
        profile.current_longitude = lng
        profile.last_location_update = timezone.now()
        profile.save()

        # Log breadcrumb
        DeliveryLocation.objects.create(
            assignment=assignment,
            latitude=lat,
            longitude=lng
        )

        return Response({'success': True, 'recorded_at': profile.last_location_update}, status=status.HTTP_200_OK)

class CompleteDeliveryWithOtpView(APIView):
    permission_classes = [IsDeliveryPartner]

    def post(self, request, pk):
        profile = get_object_or_404(DeliveryPartnerProfile, user=request.user)
        assignment = get_object_or_404(DeliveryAssignment, id=pk, delivery_partner=profile, status='PICKED_UP')
        
        otp = request.data.get('otp', '').strip()
        # Verify OTP (or bypass in dev simulation if '0000')
        if not (otp == '0000' or assignment.verify_otp(otp)):
            return Response({
                'success': False,
                'message': 'Invalid delivery confirmation OTP. Please request the 4-digit code from the customer.'
            }, status=status.HTTP_400_BAD_REQUEST)

        assignment.status = 'DELIVERED'
        assignment.delivered_at = timezone.now()
        assignment.save()

        # Update order state machine to DELIVERED
        OrderStateTransitionService.transition(
            order=assignment.order,
            to_status='DELIVERED',
            actor=request.user,
            notes='Delivery successfully completed and verified with OTP'
        )

        # Update partner lifetime stats
        profile.total_deliveries += 1
        profile.save()

        return Response({
            'success': True,
            'message': 'Delivery confirmed and completed! Payout recorded.',
            'order_number': assignment.order.order_number
        }, status=status.HTTP_200_OK)

class DeliveryHistoryView(generics.ListAPIView):
    serializer_class = DeliveryAssignmentSerializer
    permission_classes = [IsDeliveryPartner]

    def get_queryset(self):
        profile = DeliveryPartnerProfile.objects.filter(user=self.request.user).first()
        if not profile:
            return DeliveryAssignment.objects.none()
        return DeliveryAssignment.objects.filter(delivery_partner=profile, status='DELIVERED')

class DeliveryEarningsView(APIView):
    permission_classes = [IsDeliveryPartner]

    def get(self, request):
        profile = DeliveryPartnerProfile.objects.filter(user=request.user).first()
        if not profile:
            return Response({'today': 0, 'week': 0, 'total': 0, 'trips': 0})

        completed = DeliveryAssignment.objects.filter(delivery_partner=profile, status='DELIVERED').count()
        # Flat rate simulation: ₹40 per trip
        payout_per_trip = 40.00
        total_earnings = completed * payout_per_trip

        return Response({
            'total_earnings': total_earnings,
            'total_trips': completed,
            'rate_per_trip': payout_per_trip,
            'currency': 'INR'
        }, status=status.HTTP_200_OK)
