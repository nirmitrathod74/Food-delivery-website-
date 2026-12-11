from django.db import transaction
from rest_framework.exceptions import ValidationError, PermissionDenied
from .models import Order, OrderStatusHistory
from apps.payments.models import Refund

VALID_TRANSITIONS = {
    'PENDING_PAYMENT': ['PLACED', 'CANCELLED'],
    'PLACED': ['ACCEPTED', 'REJECTED', 'CANCELLED'],
    'ACCEPTED': ['PREPARING', 'CANCELLED'],
    'PREPARING': ['READY_FOR_PICKUP'],
    'READY_FOR_PICKUP': ['PICKED_UP'],
    'PICKED_UP': ['OUT_FOR_DELIVERY'],
    'OUT_FOR_DELIVERY': ['DELIVERED'],
    'DELIVERED': [],
    'REJECTED': [],
    'CANCELLED': []
}

class OrderStateTransitionService:
    @staticmethod
    def transition(order: Order, to_status: str, actor=None, notes=None, rejection_reason=None):
        from_status = order.status

        # Admin override exception
        is_admin = actor and (actor.is_staff or actor.is_superuser or actor.has_role('ADMIN'))
        
        if not is_admin:
            allowed = VALID_TRANSITIONS.get(from_status, [])
            if to_status not in allowed:
                raise ValidationError(f"Invalid status transition from {from_status} to {to_status}.")

        with transaction.atomic():
            order.status = to_status
            if rejection_reason:
                order.cancellation_reason = rejection_reason
            
            # If transitioning to DELIVERED and COD, mark payment as PAID
            if to_status == 'DELIVERED' and order.payment_method == 'COD':
                order.payment_status = 'PAID'

            # If moving to CANCELLED or REJECTED after payment was made, initiate refund
            if to_status in ['CANCELLED', 'REJECTED'] and order.payment_status == 'PAID':
                Refund.objects.get_or_create(
                    order=order,
                    customer=order.customer,
                    defaults={
                        'reason': f"Order {to_status.lower()}: {notes or rejection_reason or 'No reason provided'}",
                        'requested_amount': order.total_amount,
                        'status': 'REQUESTED'
                    }
                )

            order.save()

            OrderStatusHistory.objects.create(
                order=order,
                from_status=from_status,
                to_status=to_status,
                changed_by=actor,
                notes=notes or rejection_reason or ''
            )

        # Broadcast real-time order update to Channels group
        try:
            from channels.layers import get_channel_layer
            from asgiref.sync import async_to_sync
            channel_layer = get_channel_layer()
            if channel_layer:
                active_assignment = order.delivery_assignments.filter(status__in=['ACCEPTED', 'PICKED_UP', 'DELIVERED']).first()
                otp = active_assignment.delivery_otp if active_assignment else None
                partner_info = None
                if active_assignment:
                    dp = active_assignment.delivery_partner
                    partner_info = {
                        'id': str(dp.id),
                        'name': dp.user.get_full_name() or dp.user.first_name or 'Delivery Partner',
                        'phone': dp.user.phone,
                        'vehicle_type': dp.vehicle_type,
                        'vehicle_number': dp.vehicle_number,
                        'rating': float(dp.rating)
                    }

                async_to_sync(channel_layer.group_send)(
                    f'order_{order.id}',
                    {
                        'type': 'order_status_update',
                        'status': to_status,
                        'order_id': str(order.id),
                        'payment_status': order.payment_status,
                        'delivery_otp': otp,
                        'partner_info': partner_info
                    }
                )
        except Exception:
            pass

        return order

