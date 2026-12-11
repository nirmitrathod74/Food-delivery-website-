from rest_framework import serializers
from .models import MenuCategory, FoodItem

class MenuCategorySerializer(serializers.ModelSerializer):
    items_count = serializers.IntegerField(source='items.count', read_only=True)

    class Meta:
        model = MenuCategory
        fields = ['id', 'restaurant', 'name', 'description', 'display_order', 'is_active', 'items_count']
        read_only_fields = ['id', 'items_count']

class FoodItemListSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.CharField(source='restaurant.name', read_only=True)
    restaurant_slug = serializers.CharField(source='restaurant.slug', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = FoodItem
        fields = [
            'id', 'restaurant', 'restaurant_name', 'restaurant_slug',
            'category', 'category_name', 'name', 'slug', 'description',
            'image', 'price', 'is_vegetarian', 'is_vegan', 'is_available',
            'preparation_time'
        ]

class FoodItemDetailSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.CharField(source='restaurant.name', read_only=True)
    restaurant_slug = serializers.CharField(source='restaurant.slug', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    delivery_fee = serializers.DecimalField(source='restaurant.delivery_fee', max_digits=8, decimal_places=2, read_only=True)
    estimated_delivery_time = serializers.IntegerField(source='restaurant.estimated_delivery_time', read_only=True)

    class Meta:
        model = FoodItem
        fields = [
            'id', 'restaurant', 'restaurant_name', 'restaurant_slug',
            'category', 'category_name', 'name', 'slug', 'description',
            'image', 'price', 'is_vegetarian', 'is_vegan', 'is_available',
            'preparation_time', 'delivery_fee', 'estimated_delivery_time',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class MenuCategoryWithItemsSerializer(serializers.ModelSerializer):
    items = serializers.SerializerMethodField()

    class Meta:
        model = MenuCategory
        fields = ['id', 'name', 'description', 'display_order', 'items']

    def get_items(self, obj):
        active_items = obj.items.filter(is_available=True)
        return FoodItemListSerializer(active_items, many=True).data

