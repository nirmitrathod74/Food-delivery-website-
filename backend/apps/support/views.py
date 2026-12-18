from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import ContactEnquiry, SupportTicket

class ContactSubmitView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        name = request.data.get('name', '').strip()
        email = request.data.get('email', '').strip()
        subject = request.data.get('subject', '').strip()
        message = request.data.get('message', '').strip()
        consent = request.data.get('consent', False)

        if not (name and email and subject and message):
            return Response({'success': False, 'message': 'All fields are required.'}, status=status.HTTP_400_BAD_REQUEST)

        if not consent:
            return Response({'success': False, 'message': 'You must accept the terms to send a message.'}, status=status.HTTP_400_BAD_REQUEST)

        enquiry = ContactEnquiry.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )

        return Response({
            'success': True,
            'message': 'Thank you! Your inquiry has been received. Our support team will get in touch shortly.',
            'enquiry_id': str(enquiry.id)
        }, status=status.HTTP_201_CREATED)

class SupportTicketCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        subject = request.data.get('subject', '').strip()
        description = request.data.get('description', '').strip()
        order_id = request.data.get('order_id')

        if not (subject and description):
            return Response({'success': False, 'message': 'Subject and description are required.'}, status=status.HTTP_400_BAD_REQUEST)

        order = None
        if order_id:
            from apps.orders.models import Order
            order = Order.objects.filter(id=order_id, customer=request.user).first()
            if not order:
                return Response({
                    'success': False,
                    'message': 'Invalid order reference or order does not belong to you.'
                }, status=status.HTTP_403_FORBIDDEN)

        ticket = SupportTicket.objects.create(
            customer=request.user,
            order=order,
            subject=subject,
            description=description
        )

        return Response({
            'success': True,
            'message': 'Support ticket opened.',
            'ticket_id': str(ticket.id)
        }, status=status.HTTP_201_CREATED)

