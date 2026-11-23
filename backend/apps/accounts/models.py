import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.core.validators import RegexValidator

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        
        # By default, every registered user receives the CUSTOMER role
        UserRole.objects.get_or_create(user=user, role='CUSTOMER')
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        user = self.create_user(email, password, **extra_fields)
        UserRole.objects.get_or_create(user=user, role='ADMIN')
        return user

class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True)
    phone_regex = RegexValidator(
        regex=r'^\+?91?[6-9]\d{9}$',
        message="Phone number must be a valid 10-digit Indian mobile number, optionally prefixed with +91."
    )
    phone = models.CharField(validators=[phone_regex], max_length=15, blank=True, null=True, db_index=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150, blank=True)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name']

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.email} ({self.get_full_name()})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def get_short_name(self):
        return self.first_name

    def has_role(self, role_name):
        return self.roles.filter(role=role_name).exists()

    @property
    def role_list(self):
        return list(self.roles.values_list('role', flat=True))


class UserRole(models.Model):
    ROLE_CHOICES = (
        ('CUSTOMER', 'Customer'),
        ('RESTAURANT_OWNER', 'Restaurant Owner'),
        ('DELIVERY_PARTNER', 'Delivery Partner'),
        ('ADMIN', 'Super Admin'),
        ('OPERATIONS_ADMIN', 'Operations Admin'),
        ('FINANCE_ADMIN', 'Finance Admin'),
        ('SUPPORT_ADMIN', 'Support Admin'),
        ('KITCHEN_ADMIN', 'Kitchen Onboarding Admin'),
        ('DELIVERY_ADMIN', 'Delivery Operations Admin'),
        ('ANALYTICS_VIEWER', 'Analytics Viewer'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='roles')
    role = models.CharField(max_length=30, choices=ROLE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'role')

    def __str__(self):
        return f"{self.user.email} - {self.role}"


class Address(models.Model):
    LABEL_CHOICES = (
        ('Home', 'Home'),
        ('Work', 'Work'),
        ('Other', 'Other'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    label = models.CharField(max_length=30, choices=LABEL_CHOICES, default='Home')
    receiver_name = models.CharField(max_length=150)
    receiver_phone = models.CharField(max_length=15)
    address_line = models.TextField(help_text="House/Flat No., Building, Street, Area")
    landmark = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=6, db_index=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_default', '-created_at']

    def save(self, *args, **kwargs):
        if self.is_default:
            # Ensure other addresses for this user are not marked default
            Address.objects.filter(user=self.user, is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.label}: {self.address_line}, {self.city} ({self.postal_code})"


class ServiceablePincode(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pincode = models.CharField(max_length=6, unique=True, db_index=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    is_serviceable = models.BooleanField(default=True, db_index=True)
    delivery_fee = models.DecimalField(max_digits=8, decimal_places=2, default=35.00)
    minimum_order_amount = models.DecimalField(max_digits=8, decimal_places=2, default=149.00)
    estimated_delivery_time = models.PositiveIntegerField(default=30, help_text="Estimated minutes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['pincode']

    def __str__(self):
        status = "Active" if self.is_serviceable else "Inactive"
        return f"{self.pincode} - {self.city}, {self.state} ({status})"

