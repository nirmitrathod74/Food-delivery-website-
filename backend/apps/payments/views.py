from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import PaymentTransaction, Refund
from .services import MockPaymentProvider
from apps.orders.models import Order

class InitiatePaymentView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, order_id):
        order = get_object_or_404(Order, id=order_id, customer=request.user)
        import uuid
        tx, _ = PaymentTransaction.objects.get_or_create(
            order=order,
            status='INITIATED',
            defaults={
                'provider': 'MOCK_PROVIDER',
                'transaction_reference': f"MOCK-TX-{uuid.uuid4().hex[:12].upper()}",
                'amount': order.total_amount,
                'currency': 'INR'
            }
        )

        return Response({
            'success': True,
            'transaction_reference': tx.transaction_reference,
            'amount': float(tx.amount),
            'currency': tx.currency,
            'order_number': order.order_number,
            'provider': 'BiteMint Mock Gateway'
        }, status=status.HTTP_200_OK)

class CompleteMockPaymentView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        tx_ref = request.data.get('transaction_reference')
        outcome = request.data.get('outcome', 'SUCCESS').upper()
        notes = request.data.get('notes')

        if outcome not in ['SUCCESS', 'FAILED', 'CANCELLED']:
            return Response({'success': False, 'message': 'Invalid simulation outcome.'}, status=status.HTTP_400_BAD_REQUEST)

        tx = PaymentTransaction.objects.filter(transaction_reference=tx_ref).first()
        if not tx:
            return Response({'success': False, 'message': 'Transaction not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Enforce that caller is the owner of the order
        if tx.order.customer != request.user and not request.user.is_staff:
            return Response({'success': False, 'message': 'Unauthorized.'}, status=status.HTTP_403_FORBIDDEN)

        updated_tx = MockPaymentProvider.complete_payment(
            transaction_reference=tx_ref,
            outcome=outcome,
            notes=notes
        )

        return Response({
            'success': True,
            'status': updated_tx.status,
            'order_id': str(updated_tx.order.id),
            'order_number': updated_tx.order.order_number,
            'message': f"Simulation complete: Payment was {updated_tx.status.lower()}."
        }, status=status.HTTP_200_OK)

class RefundRequestView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(Order, id=pk, customer=request.user)
        reason = request.data.get('reason', '').strip()
        if not reason:
            return Response({'success': False, 'message': 'A valid reason for refund must be provided.'}, status=status.HTTP_400_BAD_REQUEST)

        if order.payment_status != 'PAID':
            return Response({'success': False, 'message': 'Only paid orders are eligible for refunds.'}, status=status.HTTP_400_BAD_REQUEST)

        refund, created = Refund.objects.get_or_create(
            order=order,
            customer=request.user,
            defaults={
                'reason': reason,
                'requested_amount': order.total_amount,
                'status': 'REQUESTED'
            }
        )

        return Response({
            'success': True,
            'message': 'Refund request submitted for administrator review.',
            'refund_id': str(refund.id),
            'status': refund.status,
            'amount': float(refund.requested_amount)
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

