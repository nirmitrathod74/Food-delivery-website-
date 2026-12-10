from rest_framework import serializers
from .models import DeliveryPartnerProfile, DeliveryAssignment, DeliveryLocation
from apps.orders.serializers import OrderDetailSerializer

class DeliveryPartnerProfileSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='user.get_full_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    date_joined = serializers.DateTimeField(source='created_at', read_only=True)
    completed_deliveries = serializers.SerializerMethodField()
    active_assignment = serializers.SerializerMethodField()

    class Meta:
        model = DeliveryPartnerProfile
        fields = [
            'id', 'name', 'email', 'phone', 'vehicle_type', 'vehicle_number',
            'verification_status', 'is_available', 'current_latitude', 'current_longitude',
            'last_location_update', 'total_deliveries', 'completed_deliveries',
            'active_assignment', 'rating', 'date_joined'
        ]
        read_only_fields = ['id', 'verification_status', 'total_deliveries', 'rating', 'date_joined']

    def get_completed_deliveries(self, obj):
        return obj.assignments.filter(status='DELIVERED').count()

    def get_active_assignment(self, obj):
        active = obj.assignments.filter(status__in=['ACCEPTED', 'PICKED_UP']).first()
        if active and active.order:
            return {
                'id': str(active.id),
                'order_number': active.order.order_number,
                'status': active.status,
                'restaurant_name': active.order.restaurant.name if active.order.restaurant else ''
            }
        return None

class DeliveryAssignmentSerializer(serializers.ModelSerializer):
    order_details = OrderDetailSerializer(source='order', read_only=True)
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    restaurant_name = serializers.CharField(source='order.restaurant.name', read_only=True)
    restaurant_address = serializers.CharField(source='order.restaurant.address', read_only=True)
    restaurant_phone = serializers.CharField(source='order.restaurant.phone', read_only=True)
    restaurant_city = serializers.CharField(source='order.restaurant.city', read_only=True)
    customer_name = serializers.CharField(source='order.customer.get_full_name', read_only=True)
    customer_phone = serializers.CharField(source='order.customer.phone', read_only=True)
    restaurant_latitude = serializers.FloatField(source='order.restaurant.latitude', read_only=True, default=23.0225)
    restaurant_longitude = serializers.FloatField(source='order.restaurant.longitude', read_only=True, default=72.5714)
    customer_latitude = serializers.SerializerMethodField()
    customer_longitude = serializers.SerializerMethodField()
    partner_latitude = serializers.FloatField(source='delivery_partner.current_latitude', read_only=True, default=None)
    partner_longitude = serializers.FloatField(source='delivery_partner.current_longitude', read_only=True, default=None)
    delivery_address = serializers.SerializerMethodField()
    delivery_pincode = serializers.SerializerMethodField()
    payment_method = serializers.CharField(source='order.payment_method', read_only=True)
    order_total = serializers.DecimalField(source='order.total_amount', max_digits=10, decimal_places=2, read_only=True)
    cod_amount = serializers.SerializerMethodField()
    items_count = serializers.SerializerMethodField()
    items_summary = serializers.SerializerMethodField()
    special_instructions = serializers.CharField(source='order.special_instructions', read_only=True)
    arrived_at_restaurant = serializers.SerializerMethodField()
    arrived_at_customer = serializers.SerializerMethodField()

    class Meta:
        model = DeliveryAssignment
        fields = [
            'id', 'order', 'order_details', 'order_number', 'status', 'compensation',
            'restaurant_name', 'restaurant_address', 'restaurant_phone', 'restaurant_city',
            'restaurant_latitude', 'restaurant_longitude',
            'customer_name', 'customer_phone', 'delivery_address', 'delivery_pincode',
            'customer_latitude', 'customer_longitude',
            'partner_latitude', 'partner_longitude',
            'payment_method', 'order_total', 'cod_amount', 'items_count', 'items_summary',
            'special_instructions', 'arrived_at_restaurant', 'arrived_at_customer',
            'offered_at', 'accepted_at', 'arrived_restaurant_at', 'picked_up_at',
            'arrived_customer_at', 'delivered_at'
        ]

    def get_customer_latitude(self, obj):
        if obj.order:
            if obj.order.delivery_address and hasattr(obj.order.delivery_address, 'latitude') and obj.order.delivery_address.latitude:
                return float(obj.order.delivery_address.latitude)
            if obj.order.address_snapshot and obj.order.address_snapshot.get('latitude'):
                return float(obj.order.address_snapshot.get('latitude'))
        return 23.0450

    def get_customer_longitude(self, obj):
        if obj.order:
            if obj.order.delivery_address and hasattr(obj.order.delivery_address, 'longitude') and obj.order.delivery_address.longitude:
                return float(obj.order.delivery_address.longitude)
            if obj.order.address_snapshot and obj.order.address_snapshot.get('longitude'):
                return float(obj.order.address_snapshot.get('longitude'))
        return 72.5850

    def get_delivery_address(self, obj):
        if obj.order:
            if obj.order.delivery_address:
                addr = obj.order.delivery_address
                parts = [p for p in [addr.street_address, addr.landmark, addr.city] if p]
                return ", ".join(parts)
            if obj.order.address_snapshot:
                snap = obj.order.address_snapshot
                parts = [p for p in [snap.get('street_address'), snap.get('landmark'), snap.get('city')] if p]
                return ", ".join(parts)
        return "Ahmedabad Delivery Address"

    def get_delivery_pincode(self, obj):
        if obj.order:
            if obj.order.delivery_address:
                return obj.order.delivery_address.postal_code
            if obj.order.address_snapshot:
                return obj.order.address_snapshot.get('postal_code', '380001')
        return "380001"

    def get_cod_amount(self, obj):
        if obj.order and obj.order.payment_method == 'COD':
            return float(obj.order.total_amount)
        return 0.0

    def get_items_count(self, obj):
        if obj.order:
            return sum(item.quantity for item in obj.order.items.all())
        return 0

    def get_items_summary(self, obj):
        if obj.order:
            items = obj.order.items.select_related('menu_item').all()
            return ", ".join([f"{item.quantity}x {item.menu_item.name if item.menu_item else 'Item'}" for item in items[:3]])
        return ""

    def get_arrived_at_restaurant(self, obj):
        return obj.arrived_restaurant_at is not None

    def get_arrived_at_customer(self, obj):
        return obj.arrived_customer_at is not None
