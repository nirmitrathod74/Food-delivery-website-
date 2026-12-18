from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import Review
from apps.orders.models import Order

class CreateReviewView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        order_id = request.data.get('order_id')
        rating = int(request.data.get('rating', 5))
        comment = request.data.get('comment', '').strip()

        order = get_object_or_404(Order, id=order_id, customer=request.user)
        if order.status != 'DELIVERED':
            return Response({'success': False, 'message': 'You can only review delivered orders.'}, status=status.HTTP_400_BAD_REQUEST)

        review, created = Review.objects.get_or_create(
            order=order,
            customer=request.user,
            restaurant=order.restaurant,
            defaults={'rating': rating, 'comment': comment}
        )
        if not created:
            review.rating = rating
            review.comment = comment
            review.save()

        # Update restaurant average rating
        from django.db.models import Avg
        avg = Review.objects.filter(restaurant=order.restaurant).aggregate(Avg('rating'))['rating__avg']
        if avg:
            order.restaurant.rating = round(avg, 2)
            order.restaurant.total_reviews = Review.objects.filter(restaurant=order.restaurant).count()
            order.restaurant.save()

        return Response({
            'success': True,
            'message': 'Thank you for your review!',
            'rating': review.rating
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

class RestaurantReviewsListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]

    def list(self, request, restaurant_id=None):
        reviews = Review.objects.filter(restaurant_id=restaurant_id).select_related('customer')[:20]
        data = [{
            'id': str(r.id),
            'customer_name': r.customer.get_full_name(),
            'rating': r.rating,
            'comment': r.comment,
            'created_at': r.created_at
        } for r in reviews]
        return Response(data, status=status.HTTP_200_OK)

