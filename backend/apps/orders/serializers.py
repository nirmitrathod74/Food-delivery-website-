from rest_framework import serializers
from .models import Order, OrderItem, OrderStatusHistory
from apps.restaurants.serializers import RestaurantListSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'food_item', 'item_name', 'item_image', 'quantity', 'unit_price', 'line_total', 'special_instructions']

class OrderStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source='changed_by.get_full_name', read_only=True)

    class Meta:
        model = OrderStatusHistory
        fields = ['id', 'from_status', 'to_status', 'changed_by_name', 'notes', 'created_at']

class OrderDetailSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    restaurant = RestaurantListSerializer(read_only=True)
    customer_name = serializers.CharField(source='customer.get_full_name', read_only=True)
    customer_phone = serializers.CharField(source='customer.phone', read_only=True)
    delivery_partner_details = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'customer_name', 'customer_phone', 'restaurant',
            'delivery_address', 'address_snapshot', 'status',
            'subtotal', 'tax_amount', 'delivery_fee', 'platform_fee', 'discount_amount', 'total_amount',
            'payment_method', 'payment_status', 'special_instructions', 'cancellation_reason',
            'items', 'status_history', 'delivery_partner_details', 'placed_at', 'updated_at'
        ]

    def get_delivery_partner_details(self, obj):
        assignment = obj.delivery_assignments.filter(status__in=['ACCEPTED', 'PICKED_UP', 'DELIVERED']).first()
        if assignment:
            p = assignment.delivery_partner
            return {
                'id': str(p.id),
                'name': p.user.get_full_name(),
                'phone': p.user.phone,
                'vehicle_type': p.vehicle_type,
                'vehicle_number': p.vehicle_number,
                'rating': float(p.rating),
                'assignment_status': assignment.status
            }
        return None
