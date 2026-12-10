from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from .models import Coupon, CouponRedemption

class AvailableCouponsView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        now = timezone.now()
        return Coupon.objects.filter(is_active=True, valid_from__lte=now, valid_until__gte=now)

    def list(self, request, *args, **kwargs):
        qs = self.get_queryset()
        data = [{
            'id': str(c.id),
            'code': c.code,
            'discount_type': c.discount_type,
            'discount_value': float(c.discount_value),
            'max_discount': float(c.max_discount),
            'minimum_order_amount': float(c.minimum_order_amount),
            'description': f"{int(c.discount_value)}% OFF up to ₹{int(c.max_discount)}" if c.discount_type == 'PERCENTAGE' else f"Flat ₹{int(c.discount_value)} OFF"
        } for c in qs]
        return Response(data, status=status.HTTP_200_OK)

class ValidateCouponView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        code = request.data.get('code', '').strip()
        subtotal = float(request.data.get('subtotal', 0.0))

        coupon = Coupon.objects.filter(code__iexact=code).first()
        if not coupon or not coupon.is_valid_now():
            return Response({'success': False, 'message': 'Invalid or expired promo code.'}, status=status.HTTP_400_BAD_REQUEST)

        if subtotal < float(coupon.minimum_order_amount):
            return Response({
                'success': False,
                'message': f"Order subtotal must be at least ₹{coupon.minimum_order_amount} to apply coupon {coupon.code}."
            }, status=status.HTTP_400_BAD_REQUEST)

        # Calculate discount
        if coupon.discount_type == 'PERCENTAGE':
            computed = subtotal * (float(coupon.discount_value) / 100.0)
            discount = min(computed, float(coupon.max_discount))
        else:
            discount = min(float(coupon.discount_value), subtotal)

        return Response({
            'success': True,
            'code': coupon.code,
            'discount_applied': round(discount, 2),
            'message': f"Coupon {coupon.code} applied! You save ₹{round(discount, 2)}."
        }, status=status.HTTP_200_OK)

