import uuid
from django.db import models
from django.conf import settings

class Notification(models.Model):
    TYPE_CHOICES = (
        ('ORDER_STATUS', 'Order Status Update'),
        ('DELIVERY_ASSIGNMENT', 'Delivery Assignment'),
        ('PROMOTION', 'Promotion & Offer'),
        ('SYSTEM', 'System Alert'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=30, choices=TYPE_CHOICES, default='ORDER_STATUS')
    data = models.JSONField(default=dict, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def mark_read(self):
        from django.utils import timezone
        if not self.read_at:
            self.read_at = timezone.now()
            self.save()

    def __str__(self):
        return f"{self.user.email} - {self.title}"

