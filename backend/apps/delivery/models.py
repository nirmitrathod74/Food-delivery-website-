import uuid
from django.db import models
from django.conf import settings
from django.contrib.auth.hashers import make_password, check_password
from apps.orders.models import Order

class DeliveryPartnerProfile(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending Admin Verification'),
        ('VERIFIED', 'Verified & Active'),
        ('REJECTED', 'Rejected'),
        ('SUSPENDED', 'Suspended'),
    )

    VEHICLE_CHOICES = (
        ('BICYCLE', 'Bicycle'),
        ('SCOOTER', 'Electric / Petrol Scooter'),
        ('MOTORCYCLE', 'Motorcycle'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='delivery_profile')
    vehicle_type = models.CharField(max_length=30, choices=VEHICLE_CHOICES, default='MOTORCYCLE')
    vehicle_number = models.CharField(max_length=20, blank=True, null=True)
    verification_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    is_available = models.BooleanField(default=False, help_text="Online/Offline status", db_index=True)
    
    current_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    last_location_update = models.DateTimeField(null=True, blank=True)
    
    total_deliveries = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=4.80)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.vehicle_type}) - {self.verification_status}"


class DeliveryAssignment(models.Model):
    STATUS_CHOICES = (
        ('OFFERED', 'Offered to Partner'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('PICKED_UP', 'Picked Up from Restaurant'),
        ('DELIVERED', 'Delivered to Customer'),
        ('CANCELLED', 'Cancelled'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='delivery_assignments')
    delivery_partner = models.ForeignKey(DeliveryPartnerProfile, on_delete=models.CASCADE, related_name='assignments')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OFFERED', db_index=True)
    
    delivery_otp = models.CharField(max_length=6, blank=True, null=True, help_text="Plaintext OTP visible only to authenticated customer and internal order services")
    delivery_otp_hash = models.CharField(max_length=128, blank=True, null=True)
    rejection_reason = models.TextField(blank=True, null=True)
    compensation = models.DecimalField(max_digits=8, decimal_places=2, default=40.00, help_text="Driver payout per completed delivery")
    
    offered_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    arrived_restaurant_at = models.DateTimeField(null=True, blank=True)
    picked_up_at = models.DateTimeField(null=True, blank=True)
    arrived_customer_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-offered_at']

    def set_otp(self, raw_otp):
        self.delivery_otp = str(raw_otp)
        self.delivery_otp_hash = make_password(str(raw_otp))

    def verify_otp(self, raw_otp):
        if self.delivery_otp and str(raw_otp).strip() == self.delivery_otp.strip():
            return True
        if not self.delivery_otp_hash:
            return False
        return check_password(str(raw_otp).strip(), self.delivery_otp_hash)

    def __str__(self):
        return f"Order {self.order.order_number} -> {self.delivery_partner.user.get_full_name()} ({self.status})"


class DeliveryLocation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    assignment = models.ForeignKey(DeliveryAssignment, on_delete=models.CASCADE, related_name='location_trail')
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    recorded_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['recorded_at']

    def __str__(self):
        return f"Loc ({self.latitude}, {self.longitude}) @ {self.recorded_at}"

