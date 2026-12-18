from django.db import transaction
from .models import PaymentTransaction, Refund
from apps.orders.models import Order
from apps.orders.services import OrderStateTransitionService

class MockPaymentProvider:
    """
    Zero-Cost Mock Payment Provider Simulation Engine.
    Simulates gateway authorizations, card/UPI charges, declines, and refunds.
    """
    PROVIDER_NAME = 'MOCK_PROVIDER'

    @classmethod
    def complete_payment(cls, transaction_reference: str, outcome: str, notes: str = None):
        tx = PaymentTransaction.objects.select_related('order').get(transaction_reference=transaction_reference)
        order = tx.order

        with transaction.atomic():
            if outcome == 'SUCCESS':
                tx.status = 'SUCCESS'
                tx.response_metadata = {
                    'simulation_mode': True,
                    'auth_code': 'MOCK-AUTH-OK-200',
                    'message': 'Simulated payment completed successfully. Zero real money transferred.'
                }
                tx.save()

                order.payment_status = 'PAID'
                order.save()

                OrderStateTransitionService.transition(
                    order=order,
                    to_status='PLACED',
                    actor=order.customer,
                    notes='Simulated online payment authorized.'
                )

                # Clear cart upon verified payment authorization
                from apps.cart.models import Cart
                try:
                    user_cart = Cart.objects.get(customer=order.customer)
                    user_cart.items.all().delete()
                    user_cart.restaurant = None
                    user_cart.save()
                except Cart.DoesNotExist:
                    pass

            elif outcome == 'FAILED':
                tx.status = 'FAILED'
                tx.response_metadata = {
                    'simulation_mode': True,
                    'error_code': 'MOCK-DECLINE-402',
                    'message': notes or 'Simulated payment declined by mock issuer.'
                }
                tx.save()

                order.payment_status = 'FAILED'
                order.save()

            elif outcome == 'CANCELLED':
                tx.status = 'CANCELLED'
                tx.response_metadata = {
                    'simulation_mode': True,
                    'message': 'Simulated checkout window dismissed by user.'
                }
                tx.save()

        return tx

    @classmethod
    def process_refund(cls, refund: Refund, outcome: str = 'SUCCESS', admin_notes: str = None):
        with transaction.atomic():
            if outcome == 'SUCCESS':
                refund.status = 'PROCESSED'
                refund.approved_amount = refund.requested_amount
                refund.admin_notes = admin_notes or 'Simulated refund approved and credited.'
                refund.save()

                refund.order.payment_status = 'REFUNDED'
                refund.order.save()
            else:
                refund.status = 'REJECTED'
                refund.admin_notes = admin_notes or 'Refund request declined.'
                refund.save()

        return refund
