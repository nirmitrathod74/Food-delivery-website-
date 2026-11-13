from rest_framework import serializers
from .models import DeliveryPartnerProfile, DeliveryAssignment, DeliveryLocation
from apps.orders.serializers import OrderDetailSerializer

class DeliveryPartnerProfileSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='user.get_full_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)

    class Meta:
        model = DeliveryPartnerProfile
        fields = [
            'id', 'name', 'email', 'phone', 'vehicle_type', 'vehicle_number',
            'verification_status', 'is_available', 'current_latitude', 'current_longitude',
            'last_location_update', 'total_deliveries', 'rating'
        ]
        read_only_fields = ['id', 'verification_status', 'total_deliveries', 'rating']

class DeliveryAssignmentSerializer(serializers.ModelSerializer):
    order_details = OrderDetailSerializer(source='order', read_only=True)

    class Meta:
        model = DeliveryAssignment
        fields = [
            'id', 'order', 'order_details', 'status',
            'offered_at', 'accepted_at', 'picked_up_at', 'delivered_at'
        ]
