import uuid
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from apps.restaurants.models import Restaurant
from apps.menu.models import FoodItem

class Cart(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='active_cart')
    restaurant = models.ForeignKey(Restaurant, on_delete=models.SET_NULL, null=True, blank=True, related_name='active_carts')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        restr_name = self.restaurant.name if self.restaurant else "Empty"
        return f"Cart of {self.customer.email} [{restr_name}]"

    def calculate_totals(self, coupon=None, delivery_fee=35.00):
        subtotal = sum(item.food_item.price * item.quantity for item in self.items.select_related('food_item'))
        tax_rate = 0.05 # 5% GST on food
        tax_amount = round(float(subtotal) * tax_rate, 2)
        platform_fee = 5.00 if subtotal > 0 else 0.00
        delivery_charge = float(delivery_fee) if subtotal > 0 else 0.00
        
        discount_amount = 0.00
        if coupon and subtotal >= float(coupon.minimum_order_amount):
            if coupon.discount_type == 'PERCENTAGE':
                computed = float(subtotal) * (float(coupon.discount_value) / 100.0)
                discount_amount = min(computed, float(coupon.max_discount))
            else:
                discount_amount = min(float(coupon.discount_value), float(subtotal))
        
        total_amount = max(0.00, float(subtotal) + tax_amount + platform_fee + delivery_charge - discount_amount)
        
        return {
            'subtotal': float(subtotal),
            'tax_amount': tax_amount,
            'platform_fee': platform_fee,
            'delivery_fee': delivery_charge,
            'discount_amount': round(discount_amount, 2),
            'total_amount': round(total_amount, 2),
            'item_count': sum(item.quantity for item in self.items.all())
        }


class CartItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    special_instructions = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('cart', 'food_item')

    def clean(self):
        if self.quantity <= 0:
            raise ValidationError({'quantity': "Quantity must be greater than zero."})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.quantity}x {self.food_item.name}"

