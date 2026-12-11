import uuid
from django.db import models
from django.conf import settings
from apps.orders.models import Order

class PaymentTransaction(models.Model):
    STATUS_CHOICES = (
        ('INITIATED', 'Initiated'),
        ('SUCCESS', 'Successful'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments')
    provider = models.CharField(max_length=30, default='MOCK_PROVIDER')
    transaction_reference = models.CharField(max_length=100, unique=True, db_index=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='INITIATED', db_index=True)
    response_metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.transaction_reference} - {self.status} (₹{self.amount})"


class Refund(models.Model):
    STATUS_CHOICES = (
        ('REQUESTED', 'Requested by Customer'),
        ('APPROVED', 'Approved by Admin'),
        ('REJECTED', 'Rejected by Admin'),
        ('PROCESSED', 'Processed'),
        ('FAILED', 'Failed'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment = models.ForeignKey(PaymentTransaction, on_delete=models.SET_NULL, null=True, blank=True, related_name='refunds')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='refunds')
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.RESTRICT, related_name='refunds')
    reason = models.TextField()
    requested_amount = models.DecimalField(max_digits=10, decimal_places=2)
    approved_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='REQUESTED', db_index=True)
    admin_notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Refund {self.id} for Order {self.order.order_number} ({self.status})"


class PartnerSettlement(models.Model):
    SETTLEMENT_TYPE_CHOICES = (
        ('RESTAURANT', 'Kitchen Partner Settlement'),
        ('DELIVERY_PARTNER', 'Delivery Partner Settlement'),
    )
    STATUS_CHOICES = (
        ('PENDING', 'Pending Approval'),
        ('PROCESSING', 'Processing Transfer'),
        ('COMPLETED', 'Completed & Paid'),
        ('FAILED', 'Failed / Held'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    settlement_reference = models.CharField(max_length=60, unique=True, db_index=True)
    settlement_type = models.CharField(max_length=20, choices=SETTLEMENT_TYPE_CHOICES, db_index=True)
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, null=True, blank=True, related_name='settlements')
    delivery_partner = models.ForeignKey('delivery.DeliveryPartnerProfile', on_delete=models.CASCADE, null=True, blank=True, related_name='settlements')

    period_start = models.DateField()
    period_end = models.DateField()

    gross_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    commission_deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    tax_deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    cod_collected = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    refund_deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    net_payable = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    payout_method = models.CharField(max_length=50, default='NEFT_BANK_TRANSFER')
    payout_account_mask = models.CharField(max_length=50, blank=True, null=True)
    utr_number = models.CharField(max_length=100, blank=True, null=True)
    orders_count = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True, null=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        partner_name = self.restaurant.name if self.restaurant else (self.delivery_partner.user.get_full_name() if self.delivery_partner else "Unknown")
        return f"Settlement {self.settlement_reference} - {partner_name} (₹{self.net_payable}) [{self.status}]"


