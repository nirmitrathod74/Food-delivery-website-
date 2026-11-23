from rest_framework import serializers, exceptions
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, UserRole, Address, ServiceablePincode

class UserRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserRole
        fields = ['id', 'role', 'created_at']

class UserSerializer(serializers.ModelSerializer):
    roles = serializers.SlugRelatedField(many=True, read_only=True, slug_field='role')
    role = serializers.SerializerMethodField()
    partner_status = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'phone', 'first_name', 'last_name', 'role', 'roles', 'partner_status', 'is_staff', 'is_email_verified', 'is_active', 'created_at']
        read_only_fields = ['id', 'email', 'role', 'roles', 'partner_status', 'is_staff', 'is_email_verified', 'created_at']

    def get_role(self, obj):
        first_role = obj.roles.first()
        if first_role:
            return first_role.role
        if obj.is_superuser or obj.is_staff:
            return 'ADMIN'
        return 'CUSTOMER'

    def get_partner_status(self, obj):
        if obj.has_role('RESTAURANT_OWNER') or obj.owned_restaurants.exists():
            rest = obj.owned_restaurants.first()
            if rest:
                return {
                    'type': 'RESTAURANT',
                    'status': rest.approval_status,
                    'is_approved': rest.approval_status == 'APPROVED',
                    'name': rest.name,
                    'reference_id': f"BM-KIT-{str(rest.id)[:8].upper()}"
                }
        if hasattr(obj, 'delivery_profile'):
            profile = obj.delivery_profile
            return {
                'type': 'DELIVERY',
                'status': profile.verification_status,
                'is_approved': profile.verification_status == 'VERIFIED',
                'vehicle_number': profile.vehicle_number,
                'reference_id': f"BM-RDR-{str(profile.id)[:8].upper()}"
            }
        return None

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['email', 'phone', 'first_name', 'last_name', 'password', 'password_confirm']

    def validate_first_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("First name is required.")
        return value.strip()

    def validate_email(self, value):
        val = value.strip().lower()
        if User.objects.filter(email__iexact=val).exists():
            raise serializers.ValidationError("An account with this email address already exists.")
        return val

    def validate_phone(self, value):
        if not value:
            raise serializers.ValidationError("Phone number is required.")
        cleaned = value.strip().replace(' ', '').replace('-', '')
        if not (cleaned.startswith('+91') or cleaned.startswith('91') or len(cleaned) == 10):
            raise serializers.ValidationError("Please provide a valid Indian mobile number.")
        if len(cleaned) == 10 and cleaned.isdigit():
            cleaned = f"+91{cleaned}"
        elif cleaned.startswith('91') and len(cleaned) == 12 and cleaned[2:].isdigit():
            cleaned = f"+{cleaned}"
        return cleaned

    def validate(self, attrs):
        pw = attrs.get('password', '')
        pw_confirm = attrs.get('password_confirm', '')

        if pw != pw_confirm:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})

        if len(pw) < 8:
            raise serializers.ValidationError({"password": "Password must be at least 8 characters long."})
        if not any(c.isalpha() for c in pw):
            raise serializers.ValidationError({"password": "Password must contain at least one letter."})
        if not any(c.isdigit() for c in pw):
            raise serializers.ValidationError({"password": "Password must contain at least one number."})

        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user

class LoginSerializer(serializers.Serializer):
    email = serializers.CharField(required=False, allow_blank=True)
    username = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        identifier = (attrs.get('email') or attrs.get('username') or '').strip()
        password = attrs.get('password')

        if not identifier or not password:
            raise serializers.ValidationError("Both email/phone and password are required.")

        # Resolve user by email OR phone
        user_obj = None
        if '@' in identifier:
            user_obj = User.objects.filter(email__iexact=identifier).first()
        else:
            clean_phone = identifier.replace(' ', '').replace('-', '')
            if clean_phone.startswith('+91'):
                clean_phone = clean_phone[3:]
            elif clean_phone.startswith('91') and len(clean_phone) > 10:
                clean_phone = clean_phone[2:]
            user_obj = User.objects.filter(phone__icontains=clean_phone).first()
            if not user_obj:
                user_obj = User.objects.filter(email__iexact=identifier).first()

        if user_obj and not user_obj.is_active:
            raise exceptions.AuthenticationFailed("This account has been deactivated or suspended.")

        user = None
        if user_obj:
            user = authenticate(request=self.context.get('request'), email=user_obj.email, password=password)
        else:
            # Fallback authenticate attempt
            user = authenticate(request=self.context.get('request'), email=identifier, password=password)

        if not user:
            raise exceptions.AuthenticationFailed("Invalid email, phone number, or password.")

        if not user.is_active:
            raise exceptions.AuthenticationFailed("This account has been deactivated or suspended.")

        attrs['user'] = user
        return attrs

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = [
            'id', 'label', 'receiver_name', 'receiver_phone', 
            'address_line', 'landmark', 'city', 'state', 'postal_code', 
            'latitude', 'longitude', 'is_default', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def validate_postal_code(self, value):
        if not (value.isdigit() and len(value) == 6):
            raise serializers.ValidationError("PIN code must be a valid 6-digit Indian postal code.")
        return value

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class ServiceablePincodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceablePincode
        fields = [
            'id', 'pincode', 'city', 'state', 'is_serviceable', 
            'delivery_fee', 'minimum_order_amount', 'estimated_delivery_time',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

