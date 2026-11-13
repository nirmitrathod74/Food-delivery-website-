from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction
from django.shortcuts import get_object_or_404
import uuid

from .models import Order, OrderItem, OrderStatusHistory
from .serializers import OrderDetailSerializer
from .services import OrderStateTransitionService
from apps.cart.models import Cart
from apps.accounts.models import Address, ServiceablePincode
from apps.coupons.models import Coupon, CouponRedemption
from apps.payments.models import PaymentTransaction
from common.utils import generate_order_number, generate_otp, calculate_haversine_distance

class OrderListView(generics.ListAPIView):
    serializer_class = OrderDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or user.has_role('ADMIN'):
            return Order.objects.all().select_related('customer', 'restaurant').prefetch_related('items')
        return Order.objects.filter(customer=user).select_related('restaurant').prefetch_related('items')

class ActiveOrdersListView(generics.ListAPIView):
    serializer_class = OrderDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(
            customer=self.request.user,
            status__in=['PLACED', 'ACCEPTED', 'PREPARING', 'READY_FOR_PICKUP', 'PICKED_UP', 'OUT_FOR_DELIVERY']
        ).select_related('restaurant').prefetch_related('items')

class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or user.has_role('ADMIN'):
            return Order.objects.all()
        return Order.objects.filter(customer=user)

class CreateOrderView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        cart = Cart.objects.filter(customer=user).first()
        if not cart or not cart.items.exists():
            return Response({'success': False, 'message': 'Cannot place order with an empty cart.'}, status=status.HTTP_400_BAD_REQUEST)

        address_id = request.data.get('address_id')
        payment_method = request.data.get('payment_method', 'MOCK_ONLINE')
        coupon_code = request.data.get('coupon_code')
        special_instructions = request.data.get('special_instructions', '')
        idempotency_key = request.data.get('idempotency_key')

        if idempotency_key:
            existing = Order.objects.filter(idempotency_key=idempotency_key).first()
            if existing:
                return Response({
                    'success': True,
                    'message': 'Order already placed.',
                    'order': OrderDetailSerializer(existing).data
                }, status=status.HTTP_200_OK)

        address = Address.objects.filter(id=address_id, user=user).first()
        if not address:
            return Response({'success': False, 'message': 'Please provide a valid saved delivery address.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check PIN code serviceability
        zone = ServiceablePincode.objects.filter(pincode=address.postal_code, is_serviceable=True).first()
        if not zone:
            return Response({
                'success': False,
                'message': f"Delivery is not serviceable to PIN code {address.postal_code}."
            }, status=status.HTTP_400_BAD_REQUEST)

        coupon = None
        if coupon_code:
            coupon = Coupon.objects.filter(code__iexact=coupon_code.strip()).first()
            if not (coupon and coupon.is_valid_now()):
                coupon = None

        with transaction.atomic():
            totals = cart.calculate_totals(coupon=coupon, delivery_fee=zone.delivery_fee)

            # Enforce minimum order threshold
            if totals['subtotal'] < float(cart.restaurant.minimum_order_amount):
                return Response({
                    'success': False,
                    'message': f"Minimum order amount for {cart.restaurant.name} is ₹{cart.restaurant.minimum_order_amount}."
                }, status=status.HTTP_400_BAD_REQUEST)

            address_snapshot = {
                'receiver_name': address.receiver_name,
                'receiver_phone': address.receiver_phone,
                'address_line': address.address_line,
                'landmark': address.landmark,
                'city': address.city,
                'state': address.state,
                'postal_code': address.postal_code,
                'latitude': float(address.latitude) if address.latitude else None,
                'longitude': float(address.longitude) if address.longitude else None,
            }

            initial_status = 'PLACED' if payment_method == 'COD' else 'PENDING_PAYMENT'

            order = Order.objects.create(
                order_number=generate_order_number(),
                customer=user,
                restaurant=cart.restaurant,
                delivery_address=address,
                address_snapshot=address_snapshot,
                status=initial_status,
                subtotal=totals['subtotal'],
                tax_amount=totals['tax_amount'],
                delivery_fee=totals['delivery_fee'],
                platform_fee=totals['platform_fee'],
                discount_amount=totals['discount_amount'],
                total_amount=totals['total_amount'],
                coupon=coupon,
                payment_method=payment_method,
                payment_status='PENDING',
                special_instructions=special_instructions,
                idempotency_key=idempotency_key
            )

            # Create immutable OrderItems
            for item in cart.items.select_related('food_item'):
                OrderItem.objects.create(
                    order=order,
                    food_item=item.food_item,
                    item_name=item.food_item.name,
                    item_image=item.food_item.image.url if item.food_item.image else None,
                    quantity=item.quantity,
                    unit_price=item.food_item.price,
                    line_total=item.food_item.price * item.quantity,
                    special_instructions=item.special_instructions
                )

            # Record coupon redemption
            if coupon:
                CouponRedemption.objects.create(
                    coupon=coupon,
                    customer=user,
                    order=order,
                    discount_applied=totals['discount_amount']
                )

            # Create initial status history entry
            OrderStatusHistory.objects.create(
                order=order,
                from_status='NONE',
                to_status=initial_status,
                changed_by=user,
                notes='Order created by customer'
            )

            # If mock online payment, initialize transaction
            mock_tx = None
            if payment_method == 'MOCK_ONLINE':
                mock_tx = PaymentTransaction.objects.create(
                    order=order,
                    provider='MOCK_PROVIDER',
                    transaction_reference=f"MOCK-TX-{uuid.uuid4().hex[:12].upper()}",
                    amount=order.total_amount,
                    currency='INR',
                    status='INITIATED'
                )

            # Clear cart atomically upon order creation
            cart.items.all().delete()
            cart.restaurant = None
            cart.save()

        return Response({
            'success': True,
            'message': 'Order placed successfully.',
            'order': OrderDetailSerializer(order).data,
            'payment': {
                'transaction_reference': mock_tx.transaction_reference if mock_tx else None,
                'amount': float(order.total_amount),
                'method': payment_method
            }
        }, status=status.HTTP_201_CREATED)

class CancelOrderView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(Order, id=pk, customer=request.user)
        reason = request.data.get('reason', 'Customer requested cancellation')

        if order.status not in ['PENDING_PAYMENT', 'PLACED', 'ACCEPTED']:
            return Response({
                'success': False,
                'message': f"Order cannot be cancelled in status '{order.status}'. Cancellation is only allowed before food preparation starts."
            }, status=status.HTTP_400_BAD_REQUEST)

        OrderStateTransitionService.transition(
            order=order,
            to_status='CANCELLED',
            actor=request.user,
            notes=reason
        )

        return Response({
            'success': True,
            'message': 'Order has been cancelled.',
            'order': OrderDetailSerializer(order).data
        }, status=status.HTTP_200_OK)

class OrderTrackingView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        order = get_object_or_404(Order, id=pk)
        user = request.user

        # Access check
        if not (user.is_staff or user.has_role('ADMIN') or order.customer == user or 
                (user.has_role('RESTAURANT_OWNER') and order.restaurant.owner == user)):
            return Response({'success': False, 'message': 'Unauthorized.'}, status=status.HTTP_403_FORBIDDEN)

        assignment = order.delivery_assignments.filter(status__in=['ACCEPTED', 'PICKED_UP', 'DELIVERED']).first()
        
        partner_loc = None
        if assignment and assignment.delivery_partner.current_latitude:
            partner_loc = {
                'latitude': float(assignment.delivery_partner.current_latitude),
                'longitude': float(assignment.delivery_partner.current_longitude),
                'last_update': assignment.delivery_partner.last_location_update
            }

        restaurant_loc = {
            'latitude': float(order.restaurant.latitude),
            'longitude': float(order.restaurant.longitude),
            'name': order.restaurant.name,
            'address': order.restaurant.address
        }

        customer_loc = {
            'latitude': order.address_snapshot.get('latitude') or 23.0225,
            'longitude': order.address_snapshot.get('longitude') or 72.5714,
            'address': order.address_snapshot.get('address_line')
        }

        # Calculate distance
        distance_km = calculate_haversine_distance(
            restaurant_loc['latitude'], restaurant_loc['longitude'],
            customer_loc['latitude'], customer_loc['longitude']
        )

        return Response({
            'order_id': str(order.id),
            'order_number': order.order_number,
            'status': order.status,
            'restaurant_location': restaurant_loc,
            'customer_location': customer_loc,
            'partner_location': partner_loc,
            'distance_km': distance_km,
            'estimated_minutes': max(10, int(distance_km * 3) + 15)
        }, status=status.HTTP_200_OK)

class OrderTimelineView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        order = get_object_or_404(Order, id=pk)
        history = order.status_history.all()
        from .serializers import OrderStatusHistorySerializer
        return Response({
            'order_number': order.order_number,
            'timeline': OrderStatusHistorySerializer(history, many=True).data
        }, status=status.HTTP_200_OK)
