from rest_framework import serializers
from .models import Order, OrderItem, OrderStatusHistory
from apps.restaurants.serializers import RestaurantListSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='item_name', read_only=True)
    food_item_name = serializers.CharField(source='item_name', read_only=True)
    image = serializers.CharField(source='item_image', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'food_item', 'item_name', 'name', 'food_item_name', 'item_image', 'image', 'quantity', 'unit_price', 'line_total', 'special_instructions']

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
    delivery_address_details = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(source='placed_at', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'customer_name', 'customer_phone', 'restaurant',
            'delivery_address', 'delivery_address_details', 'address_snapshot', 'status',
            'subtotal', 'tax_amount', 'delivery_fee', 'platform_fee', 'discount_amount', 'total_amount',
            'payment_method', 'payment_status', 'special_instructions', 'cancellation_reason',
            'items', 'status_history', 'delivery_partner_details', 'placed_at', 'created_at', 'updated_at'
        ]

    def get_delivery_address_details(self, obj):
        snap = obj.address_snapshot or {}
        if isinstance(snap, dict) and snap:
            return {
                'address_line': snap.get('address_line', ''),
                'city': snap.get('city', ''),
                'area': snap.get('landmark', '') or snap.get('area', ''),
                'postal_code': snap.get('postal_code', ''),
            }
        if obj.delivery_address:
            addr = obj.delivery_address
            return {
                'address_line': getattr(addr, 'address_line', ''),
                'city': getattr(addr, 'city', ''),
                'area': getattr(addr, 'landmark', '') or '',
                'postal_code': getattr(addr, 'postal_code', ''),
            }
        return None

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

