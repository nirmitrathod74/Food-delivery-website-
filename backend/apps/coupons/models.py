import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone
from apps.restaurants.models import Restaurant

class Coupon(models.Model):
    TYPE_CHOICES = (
        ('PERCENTAGE', 'Percentage Discount'),
        ('FIXED', 'Fixed Amount Discount'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=50, unique=True, db_index=True)
    discount_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='PERCENTAGE')
    discount_value = models.DecimalField(max_digits=8, decimal_places=2, help_text="Percentage (e.g. 20) or Flat INR amount")
    max_discount = models.DecimalField(max_digits=8, decimal_places=2, default=100.00, help_text="Maximum discount cap")
    minimum_order_amount = models.DecimalField(max_digits=8, decimal_places=2, default=199.00)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, null=True, blank=True, related_name='coupons', help_text="Leave empty for platform-wide coupon")
    usage_limit = models.PositiveIntegerField(default=1000, help_text="Total platform redemptions allowed")
    per_user_limit = models.PositiveIntegerField(default=1)
    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField()
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def is_valid_now(self):
        now = timezone.now()
        return self.is_active and self.valid_from <= now <= self.valid_until

    def __str__(self):
        return f"{self.code} ({self.discount_value}{'%' if self.discount_type == 'PERCENTAGE' else '₹'})"


class CouponRedemption(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='redemptions')
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='coupon_redemptions')
    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE, related_name='coupon_redemptions')
    discount_applied = models.DecimalField(max_digits=8, decimal_places=2)
    redeemed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.email} used {self.coupon.code} on Order #{self.order.order_number}"

