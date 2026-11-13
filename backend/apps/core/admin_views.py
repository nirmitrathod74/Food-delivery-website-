from rest_framework import generics, status, permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Sum, Count, Avg
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import AuditLog, CookieConsent
from apps.accounts.models import User, ServiceablePincode
from apps.accounts.serializers import UserSerializer, ServiceablePincodeSerializer
from apps.restaurants.models import Restaurant
from apps.restaurants.serializers import RestaurantListSerializer, RestaurantDetailSerializer
from apps.delivery.models import DeliveryPartnerProfile
from apps.delivery.serializers import DeliveryPartnerProfileSerializer
from apps.orders.models import Order
from apps.orders.serializers import OrderDetailSerializer
from apps.payments.models import PaymentTransaction, Refund
from apps.payments.services import MockPaymentProvider
from apps.coupons.models import Coupon
from apps.coupons.views import AvailableCouponsView
from common.permissions import IsAdminUser

class AdminDashboardMetricsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        total_customers = User.objects.filter(roles__role='CUSTOMER').distinct().count()
        active_customers = User.objects.filter(roles__role='CUSTOMER', is_active=True).distinct().count()
        
        total_restaurants = Restaurant.objects.count()
        pending_restaurants = Restaurant.objects.filter(approval_status='PENDING').count()
        approved_restaurants = Restaurant.objects.filter(approval_status='APPROVED').count()
        
        verified_drivers = DeliveryPartnerProfile.objects.filter(verification_status='VERIFIED').count()
        pending_drivers = DeliveryPartnerProfile.objects.filter(verification_status='PENDING').count()

        total_orders = Order.objects.count()
        delivered_orders = Order.objects.filter(status='DELIVERED').count()
        cancelled_orders = Order.objects.filter(status='CANCELLED').count()

        financials = Order.objects.filter(payment_status='PAID').aggregate(
            gross_order_value=Sum('total_amount'),
            platform_revenue=Sum('platform_fee')
        )

        pending_refunds = Refund.objects.filter(status='REQUESTED').count()
        pending_payments = PaymentTransaction.objects.filter(status='INITIATED').count()

        return Response({
            'customers': {
                'total': total_customers,
                'active': active_customers,
            },
            'restaurants': {
                'total': total_restaurants,
                'approved': approved_restaurants,
                'pending_approval': pending_restaurants
            },
            'delivery_partners': {
                'verified': verified_drivers,
                'pending_verification': pending_drivers
            },
            'orders': {
                'total': total_orders,
                'delivered': delivered_orders,
                'cancelled': cancelled_orders,
                'active': total_orders - delivered_orders - cancelled_orders
            },
            'financials': {
                'gross_order_value': float(financials['gross_order_value'] or 0.0),
                'platform_revenue': float(financials['platform_revenue'] or 0.0),
                'pending_refunds': pending_refunds,
                'pending_payments': pending_payments,
                'currency': 'INR'
            }
        }, status=status.HTTP_200_OK)

class AdminUsersListView(generics.ListAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        role = self.request.query_params.get('role')
        if role:
            return User.objects.filter(roles__role=role).distinct()
        return User.objects.all()

class AdminUserStatusUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        user = get_object_or_404(User, id=pk)
        is_active = request.data.get('is_active')
        if is_active is not None:
            user.is_active = bool(is_active)
            user.save()

            AuditLog.objects.create(
                actor=request.user,
                action='UPDATE_USER_STATUS',
                resource_type='USER',
                resource_id=str(user.id),
                metadata={'is_active': user.is_active}
            )

        return Response({'success': True, 'is_active': user.is_active}, status=status.HTTP_200_OK)

class AdminRestaurantsListView(generics.ListAPIView):
    serializer_class = RestaurantDetailSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        status_param = self.request.query_params.get('status')
        if status_param:
            return Restaurant.objects.filter(approval_status=status_param)
        return Restaurant.objects.all()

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

        return Response({'success': True, 'approval_status': 'APPROVED', 'message': f"{restaurant.name} has been approved."}, status=status.HTTP_200_OK)

class AdminRestaurantRejectView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        restaurant = get_object_or_404(Restaurant, id=pk)
        restaurant.approval_status = 'REJECTED'
        restaurant.save()

        AuditLog.objects.create(
            actor=request.user,
            action='REJECT_RESTAURANT',
            resource_type='RESTAURANT',
            resource_id=str(restaurant.id),
            metadata={'name': restaurant.name}
        )

        return Response({'success': True, 'approval_status': 'REJECTED'}, status=status.HTTP_200_OK)

class AdminDeliveryPartnersListView(generics.ListAPIView):
    serializer_class = DeliveryPartnerProfileSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        status_param = self.request.query_params.get('status')
        if status_param:
            return DeliveryPartnerProfile.objects.filter(verification_status=status_param)
        return DeliveryPartnerProfile.objects.all()

class AdminDeliveryPartnerVerifyView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        partner = get_object_or_404(DeliveryPartnerProfile, id=pk)
        action = request.data.get('action', 'VERIFY').upper()

        if action == 'VERIFY':
            partner.verification_status = 'VERIFIED'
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

        return Response({'success': True, 'verification_status': partner.verification_status}, status=status.HTTP_200_OK)

class AdminOrdersListView(generics.ListAPIView):
    serializer_class = OrderDetailSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        status_param = self.request.query_params.get('status')
        if status_param:
            return Order.objects.filter(status=status_param)
        return Order.objects.all()

class AdminPaymentsListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        txs = PaymentTransaction.objects.select_related('order')[:50]
        data = [{
            'id': str(tx.id),
            'order_number': tx.order.order_number,
            'provider': tx.provider,
            'transaction_reference': tx.transaction_reference,
            'amount': float(tx.amount),
            'status': tx.status,
            'created_at': tx.created_at
        } for tx in txs]
        return Response(data, status=status.HTTP_200_OK)

class AdminRefundsListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        refunds = Refund.objects.select_related('order', 'customer')[:50]
        data = [{
            'id': str(r.id),
            'order_number': r.order.order_number,
            'customer_name': r.customer.get_full_name(),
            'customer_email': r.customer.email,
            'reason': r.reason,
            'requested_amount': float(r.requested_amount),
            'approved_amount': float(r.approved_amount),
            'status': r.status,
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

        return Response({'success': True, 'status': updated.status, 'approved_amount': float(updated.approved_amount)}, status=status.HTTP_200_OK)

class AdminRefundRejectView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        refund = get_object_or_404(Refund, id=pk)
        notes = request.data.get('notes', 'Rejected by administrator')
        updated = MockPaymentProvider.process_refund(refund, outcome='REJECTED', admin_notes=notes)

        return Response({'success': True, 'status': updated.status}, status=status.HTTP_200_OK)

class AdminServiceablePincodeViewSet(viewsets.ModelViewSet):
    serializer_class = ServiceablePincodeSerializer
    permission_classes = [IsAdminUser]
    queryset = ServiceablePincode.objects.all()

class AdminAuditLogsListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        logs = AuditLog.objects.select_related('actor')[:100]
        data = [{
            'id': str(l.id),
            'actor_email': l.actor.email if l.actor else 'System',
            'action': l.action,
            'resource_type': l.resource_type,
            'resource_id': l.resource_id,
            'metadata': l.metadata,
            'created_at': l.created_at
        } for l in logs]
        return Response(data, status=status.HTTP_200_OK)
