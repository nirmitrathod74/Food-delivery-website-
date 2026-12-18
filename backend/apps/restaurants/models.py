import uuid
from django.db import models
from django.conf import settings
from django.utils.text import slugify

class Cuisine(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    image = models.ImageField(upload_to='cuisines/', blank=True, null=True)

    class Meta:
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Restaurant(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending Approval'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('SUSPENDED', 'Suspended'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.RESTRICT, related_name='owned_restaurants')
    name = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    description = models.TextField(blank=True, null=True)
    logo = models.ImageField(upload_to='restaurants/logos/', blank=True, null=True)
    cover_image = models.ImageField(upload_to='restaurants/covers/', blank=True, null=True)
    
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    address = models.TextField()
    city = models.CharField(max_length=100, db_index=True)
    postal_code = models.CharField(max_length=6, db_index=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, default=23.0225)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, default=72.5714)
    
    estimated_delivery_time = models.PositiveIntegerField(default=35, help_text="Estimated minutes")
    minimum_order_amount = models.DecimalField(max_digits=8, decimal_places=2, default=100.00)
    delivery_fee = models.DecimalField(max_digits=8, decimal_places=2, default=30.00)
    
    approval_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    is_open = models.BooleanField(default=True)
    is_accepting_orders = models.BooleanField(default=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=4.50)
    total_reviews = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-rating', '-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Restaurant.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.city}) - {self.approval_status}"


class RestaurantCuisine(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='cuisines')
    cuisine = models.ForeignKey(Cuisine, on_delete=models.CASCADE, related_name='restaurants')

    class Meta:
        unique_together = ('restaurant', 'cuisine')

    def __str__(self):
        return f"{self.restaurant.name} - {self.cuisine.name}"


class RestaurantOpeningHour(models.Model):
    WEEKDAY_CHOICES = (
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='opening_hours')
    weekday = models.IntegerField(choices=WEEKDAY_CHOICES)
    opening_time = models.TimeField(default='09:00:00')
    closing_time = models.TimeField(default='23:00:00')
    is_closed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('restaurant', 'weekday')
        ordering = ['weekday']

    def __str__(self):
        return f"{self.restaurant.name} - Day {self.weekday}"


class RestaurantMembership(models.Model):
    ROLE_CHOICES = (
        ('MANAGER', 'Manager'),
        ('STAFF', 'Staff'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='memberships')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='restaurant_memberships')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='STAFF')
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('restaurant', 'user')

    def __str__(self):
        return f"{self.user.email} -> {self.restaurant.name} ({self.role})"

