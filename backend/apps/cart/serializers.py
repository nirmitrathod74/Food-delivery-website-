from rest_framework import serializers
from .models import Cart, CartItem
from apps.menu.serializers import FoodItemListSerializer
from apps.menu.models import FoodItem

class CartItemSerializer(serializers.ModelSerializer):
    food_item_details = FoodItemListSerializer(source='food_item', read_only=True)
    food_item_id = serializers.UUIDField(write_only=True)
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'food_item_id', 'food_item_details', 'quantity', 'special_instructions', 'line_total']
        read_only_fields = ['id', 'food_item_details', 'line_total']

    def get_line_total(self, obj):
        return float(obj.food_item.price * obj.quantity)

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    restaurant_name = serializers.CharField(source='restaurant.name', read_only=True)
    restaurant_slug = serializers.CharField(source='restaurant.slug', read_only=True)
    restaurant_id = serializers.UUIDField(source='restaurant.id', read_only=True)
    restaurant_minimum_order = serializers.FloatField(source='restaurant.minimum_order_amount', read_only=True)
    pricing = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = [
            'id',
            'restaurant_id',
            'restaurant_name',
            'restaurant_slug',
            'restaurant_minimum_order',
            'items',
            'pricing',
            'updated_at'
        ]

    def get_pricing(self, obj):
        delivery_fee = obj.restaurant.delivery_fee if obj.restaurant else 35.00
        return obj.calculate_totals(delivery_fee=delivery_fee)

