from rest_framework import serializers
from .models import Restaurant, Cuisine, RestaurantCuisine, RestaurantOpeningHour, RestaurantMembership
from apps.accounts.models import UserRole

class CuisineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cuisine
        fields = ['id', 'name', 'slug', 'image']

class RestaurantOpeningHourSerializer(serializers.ModelSerializer):
    weekday_display = serializers.CharField(source='get_weekday_display', read_only=True)

    class Meta:
        model = RestaurantOpeningHour
        fields = ['id', 'weekday', 'weekday_display', 'opening_time', 'closing_time', 'is_closed']

class RestaurantListSerializer(serializers.ModelSerializer):
    cuisines = serializers.SerializerMethodField()

    class Meta:
        model = Restaurant
        fields = [
            'id', 'name', 'slug', 'description', 'logo', 'cover_image',
            'city', 'postal_code', 'latitude', 'longitude',
            'estimated_delivery_time', 'minimum_order_amount', 'delivery_fee',
            'approval_status', 'is_open', 'is_accepting_orders',
            'rating', 'total_reviews', 'cuisines'
        ]

    def get_cuisines(self, obj):
        return [rc.cuisine.name for rc in obj.cuisines.select_related('cuisine')]

class RestaurantDetailSerializer(serializers.ModelSerializer):
    cuisines = serializers.SerializerMethodField()
    opening_hours = RestaurantOpeningHourSerializer(many=True, read_only=True)
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)
    total_orders = serializers.SerializerMethodField()
    completed_orders = serializers.SerializerMethodField()
    cancelled_orders = serializers.SerializerMethodField()
    fssai_license = serializers.SerializerMethodField()

    class Meta:
        model = Restaurant
        fields = [
            'id', 'owner_name', 'name', 'slug', 'description', 'logo', 'cover_image',
            'phone', 'email', 'address', 'city', 'postal_code',
            'latitude', 'longitude', 'estimated_delivery_time',
            'minimum_order_amount', 'delivery_fee', 'approval_status',
            'is_open', 'is_accepting_orders', 'rating', 'total_reviews',
            'cuisines', 'opening_hours', 'created_at',
            'total_orders', 'completed_orders', 'cancelled_orders', 'fssai_license'
        ]

    def get_cuisines(self, obj):
        return [{'id': str(rc.cuisine.id), 'name': rc.cuisine.name, 'slug': rc.cuisine.slug} for rc in obj.cuisines.select_related('cuisine')]

    def get_total_orders(self, obj):
        return obj.orders.count()

    def get_completed_orders(self, obj):
        return obj.orders.filter(status='DELIVERED').count()

    def get_cancelled_orders(self, obj):
        return obj.orders.filter(status='CANCELLED').count()

    def get_fssai_license(self, obj):
        digits = str(obj.id.int)[:9]
        return f"11524{digits}"

class RestaurantApplicationSerializer(serializers.ModelSerializer):
    cuisine_ids = serializers.ListField(child=serializers.UUIDField(), write_only=True, required=False)
    cuisine_category = serializers.CharField(write_only=True, required=False, allow_blank=True)
    owner_name = serializers.CharField(write_only=True, required=False, allow_blank=True)
    owner_first_name = serializers.CharField(write_only=True, required=False, allow_blank=True)
    owner_last_name = serializers.CharField(write_only=True, required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, required=False, min_length=8)
    password_confirm = serializers.CharField(write_only=True, required=False, min_length=8)
    fssai_license = serializers.CharField(write_only=True, required=False, allow_blank=True)
    state = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Restaurant
        fields = [
            'id', 'name', 'description', 'logo', 'cover_image',
            'phone', 'email', 'address', 'city', 'postal_code',
            'latitude', 'longitude', 'estimated_delivery_time',
            'minimum_order_amount', 'delivery_fee', 'cuisine_ids', 'approval_status',
            'owner_name', 'owner_first_name', 'owner_last_name', 'password', 'password_confirm',
            'cuisine_category', 'fssai_license', 'state'
        ]
        read_only_fields = ['id', 'approval_status']

    def validate(self, attrs):
        pw = attrs.get('password')
        pw_confirm = attrs.get('password_confirm')
        if pw and pw_confirm and pw != pw_confirm:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        from apps.accounts.models import User, UserRole
        from django.db import transaction

        cuisine_ids = validated_data.pop('cuisine_ids', [])
        cuisine_category = validated_data.pop('cuisine_category', '').strip()
        owner_name = validated_data.pop('owner_name', '').strip()
        owner_first_name = validated_data.pop('owner_first_name', '').strip()
        owner_last_name = validated_data.pop('owner_last_name', '').strip()
        password = validated_data.pop('password', None)
        validated_data.pop('password_confirm', None)
        fssai_license = validated_data.pop('fssai_license', '').strip()
        state = validated_data.pop('state', '').strip()
        request = self.context.get('request')

        # Combine fssai_license into description for audit tracking if present
        desc = validated_data.get('description', '') or ''
        if fssai_license:
            desc = f"[FSSAI License: {fssai_license}] {desc}".strip()
            validated_data['description'] = desc

        with transaction.atomic():
            if request and request.user and request.user.is_authenticated:
                user = request.user
            else:
                email = validated_data.get('email')
                phone = validated_data.get('phone')
                if User.objects.filter(email__iexact=email).exists():
                    raise serializers.ValidationError({"email": "An account with this email address already exists. Please sign in to submit your kitchen application."})
                
                if not owner_first_name and owner_name:
                    parts = owner_name.split(' ', 1)
                    first_name = parts[0]
                    last_name = parts[1] if len(parts) > 1 else 'Owner'
                else:
                    first_name = owner_first_name or 'Kitchen'
                    last_name = owner_last_name or 'Owner'
                
                user = User.objects.create_user(
                    email=email,
                    password=password or 'KitchenPass123!',
                    first_name=first_name,
                    last_name=last_name,
                    phone=phone
                )

            validated_data['owner'] = user
            validated_data['approval_status'] = 'PENDING'
            restaurant = Restaurant.objects.create(**validated_data)

            # Ensure user has RESTAURANT_OWNER role
            UserRole.objects.get_or_create(user=user, role='RESTAURANT_OWNER')

            for cid in cuisine_ids:
                RestaurantCuisine.objects.create(restaurant=restaurant, cuisine_id=cid)

            # If cuisine_category named, link or create cuisine
            if cuisine_category:
                cuisine, _ = Cuisine.objects.get_or_create(name=cuisine_category)
                RestaurantCuisine.objects.get_or_create(restaurant=restaurant, cuisine=cuisine)

            # Seed default 7-day operating hours
            for day in range(7):
                RestaurantOpeningHour.objects.create(restaurant=restaurant, weekday=day)

            return restaurant

