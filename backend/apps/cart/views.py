from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
from apps.menu.models import FoodItem
from apps.accounts.models import Address, ServiceablePincode
from apps.coupons.models import Coupon

class CartView(generics.RetrieveAPIView):
    serializer_class = CartSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        cart, _ = Cart.objects.get_or_create(customer=self.request.user)
        return cart

class AddCartItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        food_item_id = request.data.get('food_item_id')
        quantity = int(request.data.get('quantity', 1))
        instructions = request.data.get('special_instructions', '')

        if quantity <= 0:
            return Response({'success': False, 'message': 'Quantity must be positive.'}, status=status.HTTP_400_BAD_REQUEST)

        food_item = FoodItem.objects.filter(id=food_item_id, is_available=True).select_related('restaurant').first()
        if not food_item:
            return Response({'success': False, 'message': 'Food item not found or currently unavailable.'}, status=status.HTTP_404_NOT_FOUND)

        cart, _ = Cart.objects.get_or_create(customer=request.user)

        # Single-restaurant rule check
        if cart.restaurant and cart.items.exists() and cart.restaurant != food_item.restaurant:
            return Response({
                'success': False,
                'conflict': True,
                'message': f"Your cart contains items from {cart.restaurant.name}. Would you like to reset your cart to add items from {food_item.restaurant.name}?",
                'existing_restaurant': {
                    'id': str(cart.restaurant.id),
                    'name': cart.restaurant.name
                },
                'new_restaurant': {
                    'id': str(food_item.restaurant.id),
                    'name': food_item.restaurant.name
                }
            }, status=status.HTTP_409_CONFLICT)

        with transaction.atomic():
            cart.restaurant = food_item.restaurant
            cart.save()

            item, created = CartItem.objects.get_or_create(
                cart=cart,
                food_item=food_item,
                defaults={'quantity': quantity, 'special_instructions': instructions}
            )
            if not created:
                item.quantity += quantity
                if instructions:
                    item.special_instructions = instructions
                item.save()

        return Response({
            'success': True,
            'message': f"Added {food_item.name} to your cart.",
            'cart': CartSerializer(cart).data
        }, status=status.HTTP_200_OK)

class ForceAddCartItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        food_item_id = request.data.get('food_item_id')
        quantity = int(request.data.get('quantity', 1))
        instructions = request.data.get('special_instructions', '')

        food_item = FoodItem.objects.filter(id=food_item_id, is_available=True).select_related('restaurant').first()
        if not food_item:
            return Response({'success': False, 'message': 'Food item not found.'}, status=status.HTTP_404_NOT_FOUND)

        cart, _ = Cart.objects.get_or_create(customer=request.user)

        with transaction.atomic():
            # Atomically clear old items and set new restaurant
            cart.items.all().delete()
            cart.restaurant = food_item.restaurant
            cart.save()

            CartItem.objects.create(
                cart=cart,
                food_item=food_item,
                quantity=quantity,
                special_instructions=instructions
            )

        return Response({
            'success': True,
            'message': f"Cart replaced with choices from {food_item.restaurant.name}.",
            'cart': CartSerializer(cart).data
        }, status=status.HTTP_200_OK)

class UpdateCartItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        cart = Cart.objects.filter(customer=request.user).first()
        if not cart:
            return Response({'success': False, 'message': 'Cart not found.'}, status=status.HTTP_404_NOT_FOUND)

        item = CartItem.objects.filter(id=pk, cart=cart).first()
        if not item:
            return Response({'success': False, 'message': 'Cart item not found.'}, status=status.HTTP_404_NOT_FOUND)

        quantity = request.data.get('quantity')
        instructions = request.data.get('special_instructions')

        if quantity is not None:
            q = int(quantity)
            if q <= 0:
                item.delete()
            else:
                item.quantity = q
                item.save()

        if instructions is not None and item.pk:
            item.special_instructions = instructions
            item.save()

        # If cart is now empty, reset restaurant association
        if not cart.items.exists():
            cart.restaurant = None
            cart.save()

        return Response({
            'success': True,
            'cart': CartSerializer(cart).data
        }, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        cart = Cart.objects.filter(customer=request.user).first()
        if not cart:
            return Response({'success': False, 'message': 'Cart not found.'}, status=status.HTTP_404_NOT_FOUND)

        CartItem.objects.filter(id=pk, cart=cart).delete()
        if not cart.items.exists():
            cart.restaurant = None
            cart.save()

        return Response({
            'success': True,
            'cart': CartSerializer(cart).data
        }, status=status.HTTP_200_OK)

class ClearCartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        cart, _ = Cart.objects.get_or_create(customer=request.user)
        cart.items.all().delete()
        cart.restaurant = None
        cart.save()
        return Response({'success': True, 'message': 'Cart cleared.'}, status=status.HTTP_200_OK)

class CheckoutPreviewView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart = Cart.objects.filter(customer=request.user).first()
        if not cart or not cart.items.exists():
            return Response({'success': False, 'message': 'Your cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)

        address_id = request.data.get('address_id')
        coupon_code = request.data.get('coupon_code')

        delivery_fee = float(cart.restaurant.delivery_fee) if cart.restaurant else 35.00
        is_serviceable = True

        if address_id:
            address = Address.objects.filter(id=address_id, user=request.user).first()
            if address:
                zone = ServiceablePincode.objects.filter(pincode=address.postal_code, is_serviceable=True).first()
                if not zone:
                    is_serviceable = False
                else:
                    delivery_fee = float(zone.delivery_fee)

        coupon = None
        if coupon_code:
            coupon = Coupon.objects.filter(code__iexact=coupon_code.strip()).first()
            if not (coupon and coupon.is_valid_now()):
                coupon = None

        pricing = cart.calculate_totals(coupon=coupon, delivery_fee=delivery_fee)
        pricing['is_serviceable'] = is_serviceable

        return Response({
            'success': True,
            'restaurant': {
                'id': str(cart.restaurant.id),
                'name': cart.restaurant.name,
                'min_order': float(cart.restaurant.minimum_order_amount)
            },
            'pricing': pricing,
            'coupon_applied': coupon.code if coupon else None
        }, status=status.HTTP_200_OK)

