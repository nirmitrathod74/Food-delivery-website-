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

    class Meta:
        model = Restaurant
        fields = [
            'id', 'owner_name', 'name', 'slug', 'description', 'logo', 'cover_image',
            'phone', 'email', 'address', 'city', 'postal_code',
            'latitude', 'longitude', 'estimated_delivery_time',
            'minimum_order_amount', 'delivery_fee', 'approval_status',
            'is_open', 'is_accepting_orders', 'rating', 'total_reviews',
            'cuisines', 'opening_hours', 'created_at'
        ]

    def get_cuisines(self, obj):
        return [{'id': str(rc.cuisine.id), 'name': rc.cuisine.name, 'slug': rc.cuisine.slug} for rc in obj.cuisines.select_related('cuisine')]

class RestaurantApplicationSerializer(serializers.ModelSerializer):
    cuisine_ids = serializers.ListField(child=serializers.UUIDField(), write_only=True, required=False)

    class Meta:
        model = Restaurant
        fields = [
            'id', 'name', 'description', 'logo', 'cover_image',
            'phone', 'email', 'address', 'city', 'postal_code',
            'latitude', 'longitude', 'estimated_delivery_time',
            'minimum_order_amount', 'delivery_fee', 'cuisine_ids', 'approval_status'
        ]
        read_only_fields = ['id', 'approval_status']

    def create(self, validated_data):
        cuisine_ids = validated_data.pop('cuisine_ids', [])
        user = self.context['request'].user
        validated_data['owner'] = user
        validated_data['approval_status'] = 'PENDING'
        restaurant = Restaurant.objects.create(**validated_data)

        # Ensure user has RESTAURANT_OWNER role
        UserRole.objects.get_or_create(user=user, role='RESTAURANT_OWNER')

        for cid in cuisine_ids:
            RestaurantCuisine.objects.create(restaurant=restaurant, cuisine_id=cid)

        # Seed default 7-day operating hours
        for day in range(7):
            RestaurantOpeningHour.objects.create(restaurant=restaurant, weekday=day)

        return restaurant
