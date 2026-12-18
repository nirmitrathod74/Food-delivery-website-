from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from .models import Restaurant, Cuisine, RestaurantCuisine, RestaurantOpeningHour, RestaurantMembership
from .serializers import (
    RestaurantListSerializer, RestaurantDetailSerializer,
    RestaurantApplicationSerializer, CuisineSerializer
)
from common.permissions import IsRestaurantOwner

class RestaurantListView(generics.ListAPIView):
    serializer_class = RestaurantListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        # Only APPROVED restaurants are visible to the public
        queryset = Restaurant.objects.filter(approval_status='APPROVED').prefetch_related('cuisines__cuisine')
        
        city = self.request.query_params.get('city')
        if city:
            queryset = queryset.filter(city__iexact=city)

        cuisine = self.request.query_params.get('cuisine')
        if cuisine:
            queryset = queryset.filter(cuisines__cuisine__slug=cuisine)

        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | 
                Q(description__icontains=search) |
                Q(cuisines__cuisine__name__icontains=search)
            ).distinct()

        is_open = self.request.query_params.get('is_open')
        if is_open is not None and is_open.lower() == 'true':
            queryset = queryset.filter(is_open=True, is_accepting_orders=True)

        ordering = self.request.query_params.get('ordering', '-rating')
        if ordering in ['rating', '-rating', 'estimated_delivery_time', '-estimated_delivery_time', 'minimum_order_amount']:
            queryset = queryset.order_by(ordering)

        return queryset

class RestaurantDetailView(generics.RetrieveAPIView):
    serializer_class = RestaurantDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        # If user is owner or admin, allow viewing any status; otherwise approved only
        user = self.request.user
        if user.is_authenticated and (user.is_staff or user.has_role('RESTAURANT_OWNER')):
            return Restaurant.objects.all().prefetch_related('cuisines__cuisine', 'opening_hours')
        return Restaurant.objects.filter(approval_status='APPROVED').prefetch_related('cuisines__cuisine', 'opening_hours')

    def get_object(self):
        lookup = self.kwargs.get('slug')
        import uuid
        is_uuid = False
        try:
            uuid.UUID(str(lookup))
            is_uuid = True
        except (ValueError, AttributeError, TypeError):
            is_uuid = False

        qs = self.get_queryset()
        try:
            if is_uuid:
                return qs.get(Q(id=lookup) | Q(slug=lookup))
            else:
                return qs.get(slug=lookup)
        except Restaurant.DoesNotExist:
            from django.http import Http404
            raise Http404("Restaurant not found")

class CuisineListView(generics.ListAPIView):
    queryset = Cuisine.objects.all()
    serializer_class = CuisineSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

class GlobalSearchView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        query = request.query_params.get('q', '').strip()
        if not query or len(query) < 2:
            return Response({'restaurants': [], 'food_items': []})

        restaurants = Restaurant.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query) | Q(cuisines__cuisine__name__icontains=query),
            approval_status='APPROVED'
        ).distinct()[:6]

        from apps.menu.models import FoodItem
        from apps.menu.serializers import FoodItemListSerializer
        food_items = FoodItem.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query),
            is_available=True,
            restaurant__approval_status='APPROVED'
        ).select_related('restaurant', 'category')[:10]

        return Response({
            'restaurants': RestaurantListSerializer(restaurants, many=True).data,
            'food_items': FoodItemListSerializer(food_items, many=True).data
        })

# --- Restaurant Owner Portal Endpoints ---

class RestaurantApplicationView(generics.CreateAPIView):
    serializer_class = RestaurantApplicationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        restaurant = serializer.save()
        return Response({
            'success': True,
            'message': 'Kitchen partner application submitted for administrator verification. Operational kitchen access will be activated upon compliance review.',
            'reference_id': f"BM-KIT-{str(restaurant.id)[:8].upper()}",
            'restaurant_id': str(restaurant.id),
            'name': restaurant.name,
            'status': restaurant.approval_status
        }, status=status.HTTP_201_CREATED)

class MyRestaurantsView(generics.ListAPIView):
    serializer_class = RestaurantDetailSerializer
    permission_classes = [IsRestaurantOwner]

    def get_queryset(self):
        return Restaurant.objects.filter(owner=self.request.user).prefetch_related('cuisines__cuisine', 'opening_hours')

class RestaurantOwnerDetailUpdateView(generics.RetrieveUpdateAPIView):
    serializer_class = RestaurantDetailSerializer
    permission_classes = [IsRestaurantOwner]

    def get_queryset(self):
        return Restaurant.objects.filter(owner=self.request.user)

from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Sum, Count, Avg, Q
from apps.orders.models import Order
from apps.orders.serializers import OrderDetailSerializer
from apps.orders.services import OrderStateTransitionService
from apps.delivery.models import DeliveryPartnerProfile, DeliveryAssignment
from apps.payments.models import PartnerSettlement
from apps.reviews.models import Review
from common.utils import generate_otp

def get_owner_restaurant(user, restaurant_id=None):
    if restaurant_id:
        return Restaurant.objects.filter(id=restaurant_id, owner=user).first()
    res = Restaurant.objects.filter(owner=user).first()
    if not res:
        membership = RestaurantMembership.objects.filter(user=user, is_active=True).first()
        if membership:
            res = membership.restaurant
    return res

class RestaurantOrdersListView(generics.ListAPIView):
    serializer_class = OrderDetailSerializer
    permission_classes = [IsRestaurantOwner]

    def get_queryset(self):
        qs = Order.objects.filter(restaurant__owner=self.request.user).select_related(
            'customer', 'restaurant', 'delivery_address'
        ).prefetch_related('items').order_by('-placed_at')

        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)

        status_param = self.request.query_params.get('status')
        if status_param:
            status_upper = status_param.upper()
            if status_upper == 'NEW':
                qs = qs.filter(status='PLACED')
            elif status_upper == 'CONFIRMED':
                qs = qs.filter(status='ACCEPTED')
            elif status_upper == 'PREPARING':
                qs = qs.filter(status='PREPARING')
            elif status_upper == 'READY':
                qs = qs.filter(status='READY_FOR_PICKUP')
            elif status_upper == 'COMPLETED':
                qs = qs.filter(status__in=['DELIVERED', 'PICKED_UP', 'OUT_FOR_DELIVERY'])
            elif status_upper == 'CANCELLED':
                qs = qs.filter(status__in=['CANCELLED', 'REJECTED'])
            elif status_upper != 'ALL':
                qs = qs.filter(status=status_upper)

        search = self.request.query_params.get('search', '').strip()
        if search:
            qs = qs.filter(
                Q(order_number__icontains=search) |
                Q(customer__first_name__icontains=search) |
                Q(customer__last_name__icontains=search) |
                Q(items__item_name__icontains=search)
            ).distinct()

        return qs

class RestaurantOrderDetailView(APIView):
    permission_classes = [IsRestaurantOwner]

    def get(self, request, pk):
        order = get_object_or_404(Order, id=pk, restaurant__owner=request.user)
        return Response(OrderDetailSerializer(order).data, status=status.HTTP_200_OK)

class RestaurantOrderAcceptView(APIView):
    permission_classes = [IsRestaurantOwner]

    def post(self, request, pk):
        order = get_object_or_404(Order, id=pk, restaurant__owner=request.user)
        OrderStateTransitionService.transition(order, 'ACCEPTED', actor=request.user, notes='Order accepted by kitchen')
        return Response({'success': True, 'message': 'Order accepted successfully.', 'order': OrderDetailSerializer(order).data})

class RestaurantOrderRejectView(APIView):
    permission_classes = [IsRestaurantOwner]

    def post(self, request, pk):
        order = get_object_or_404(Order, id=pk, restaurant__owner=request.user)
        reason = request.data.get('reason', 'Kitchen at capacity or ingredients out of stock')
        OrderStateTransitionService.transition(order, 'CANCELLED', actor=request.user, notes=f'Rejected by kitchen: {reason}', rejection_reason=reason)
        return Response({'success': True, 'message': 'Order rejected.', 'order': OrderDetailSerializer(order).data})

class RestaurantOrderPreparingView(APIView):
    permission_classes = [IsRestaurantOwner]

    def post(self, request, pk):
        order = get_object_or_404(Order, id=pk, restaurant__owner=request.user)
        OrderStateTransitionService.transition(order, 'PREPARING', actor=request.user, notes='Kitchen is preparing food')
        return Response({'success': True, 'message': 'Order is now in kitchen preparation.', 'order': OrderDetailSerializer(order).data})

class RestaurantOrderReadyView(APIView):
    permission_classes = [IsRestaurantOwner]

    def post(self, request, pk):
        order = get_object_or_404(Order, id=pk, restaurant__owner=request.user)
        OrderStateTransitionService.transition(order, 'READY_FOR_PICKUP', actor=request.user, notes='Food is ready for driver pickup')

        # Auto-dispatch assignment to an available verified delivery driver if one doesn't exist
        existing_assignment = order.delivery_assignments.filter(status__in=['OFFERED', 'ACCEPTED', 'PICKED_UP']).first()
        if not existing_assignment:
            driver_profile = DeliveryPartnerProfile.objects.filter(verification_status='VERIFIED', is_available=True).first()
            if not driver_profile:
                driver_profile = DeliveryPartnerProfile.objects.filter(verification_status='VERIFIED').first()
            
            if driver_profile:
                assignment = DeliveryAssignment.objects.create(
                    order=order,
                    delivery_partner=driver_profile,
                    status='OFFERED'
                )
                raw_otp = generate_otp(4)
                assignment.set_otp(raw_otp)
                assignment.save()

                try:
                    from channels.layers import get_channel_layer
                    from asgiref.sync import async_to_sync
                    channel_layer = get_channel_layer()
                    if channel_layer:
                        async_to_sync(channel_layer.group_send)(
                            f'order_{order.id}',
                            {
                                'type': 'order_status_update',
                                'status': 'READY_FOR_PICKUP',
                                'order_id': str(order.id),
                                'payment_status': order.payment_status,
                                'delivery_otp': str(raw_otp)
                            }
                        )
                except Exception:
                    pass

        return Response({'success': True, 'message': 'Order marked ready and dispatched to delivery fleet.', 'order': OrderDetailSerializer(order).data})


# --- Dashboard Overview Endpoint ---

class RestaurantDashboardView(APIView):
    permission_classes = [IsRestaurantOwner]

    def get(self, request):
        restaurant = get_owner_restaurant(request.user)
        if not restaurant:
            return Response({
                'restaurant': None,
                'metrics': {
                    'new_orders': 0,
                    'preparing_orders': 0,
                    'ready_orders': 0,
                    'completed_today': 0,
                    'today_sales': 0.0,
                    'pending_settlements': 0.0,
                },
                'incoming_orders': [],
                'preparation_queue': [],
                'ready_queue': [],
                'recent_activity': [],
                'performance': {'completed_total': 0, 'cancelled_total': 0, 'rating': 0.0, 'total_reviews': 0}
            }, status=status.HTTP_200_OK)

        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        orders_qs = Order.objects.filter(restaurant=restaurant)
        
        # Real Counts
        new_count = orders_qs.filter(status='PLACED').count()
        preparing_count = orders_qs.filter(status__in=['ACCEPTED', 'PREPARING']).count()
        ready_count = orders_qs.filter(status='READY_FOR_PICKUP').count()
        completed_today_qs = orders_qs.filter(status='DELIVERED', updated_at__gte=today_start)
        completed_today_count = completed_today_qs.count()

        # Today's Food Sales: sum of food subtotal for delivered orders today
        today_sales = float(completed_today_qs.aggregate(s=Sum('subtotal'))['s'] or 0.0)

        # Pending Kitchen Settlements
        pending_settlements = float(PartnerSettlement.objects.filter(
            restaurant=restaurant,
            settlement_type='RESTAURANT',
            status__in=['PENDING', 'PROCESSING']
        ).aggregate(s=Sum('net_payable'))['s'] or 0.0)

        if pending_settlements == 0:
            completed_settled_gross = float(PartnerSettlement.objects.filter(
                restaurant=restaurant,
                settlement_type='RESTAURANT',
                status='COMPLETED'
            ).aggregate(s=Sum('gross_amount'))['s'] or 0.0)
            total_delivered_subtotal = float(orders_qs.filter(status='DELIVERED').aggregate(s=Sum('subtotal'))['s'] or 0.0)
            unsettled_gross = max(0.0, total_delivered_subtotal - completed_settled_gross)
            pending_settlements = round(unsettled_gross * 0.75, 2)

        # Queues
        incoming = OrderDetailSerializer(orders_qs.filter(status='PLACED').order_by('-placed_at')[:6], many=True).data
        prep_queue = OrderDetailSerializer(orders_qs.filter(status__in=['ACCEPTED', 'PREPARING']).order_by('placed_at')[:6], many=True).data
        ready_queue = OrderDetailSerializer(orders_qs.filter(status='READY_FOR_PICKUP').order_by('-updated_at')[:6], many=True).data
        recent_activity = OrderDetailSerializer(orders_qs.exclude(status='PLACED').order_by('-updated_at')[:6], many=True).data

        completed_total = orders_qs.filter(status='DELIVERED').count()
        cancelled_total = orders_qs.filter(status__in=['CANCELLED', 'REJECTED']).count()

        return Response({
            'restaurant': {
                'id': str(restaurant.id),
                'name': restaurant.name,
                'slug': restaurant.slug,
                'approval_status': restaurant.approval_status,
                'is_open': restaurant.is_open,
                'is_accepting_orders': restaurant.is_accepting_orders,
                'rating': float(restaurant.rating),
                'total_reviews': restaurant.total_reviews,
                'phone': restaurant.phone,
                'city': restaurant.city,
                'address': restaurant.address,
                'estimated_delivery_time': restaurant.estimated_delivery_time,
                'minimum_order_amount': float(restaurant.minimum_order_amount),
            },
            'metrics': {
                'new_orders': new_count,
                'preparing_orders': preparing_count,
                'ready_orders': ready_count,
                'completed_today': completed_today_count,
                'today_sales': today_sales,
                'pending_settlements': pending_settlements,
            },
            'incoming_orders': incoming,
            'preparation_queue': prep_queue,
            'ready_queue': ready_queue,
            'recent_activity': recent_activity,
            'performance': {
                'completed_total': completed_total,
                'cancelled_total': cancelled_total,
                'rating': float(restaurant.rating),
                'total_reviews': restaurant.total_reviews,
            }
        }, status=status.HTTP_200_OK)


# --- Kitchen Operational Availability & Operating Hours ---

class RestaurantAvailabilityView(APIView):
    permission_classes = [IsRestaurantOwner]

    def get(self, request):
        restaurant = get_owner_restaurant(request.user)
        if not restaurant:
            return Response({'error': 'No restaurant found.'}, status=status.HTTP_404_NOT_FOUND)

        opening_hours = RestaurantOpeningHour.objects.filter(restaurant=restaurant).order_by('weekday')
        from .serializers import RestaurantOpeningHourSerializer
        hours_data = RestaurantOpeningHourSerializer(opening_hours, many=True).data

        return Response({
            'restaurant_id': str(restaurant.id),
            'name': restaurant.name,
            'approval_status': restaurant.approval_status,
            'is_open': restaurant.is_open,
            'is_accepting_orders': restaurant.is_accepting_orders,
            'opening_hours': hours_data,
        }, status=status.HTTP_200_OK)

    def post(self, request):
        restaurant = get_owner_restaurant(request.user)
        if not restaurant:
            return Response({'error': 'No restaurant found.'}, status=status.HTTP_404_NOT_FOUND)

        # Requirement: An approved restaurant may be paused/closed, but a suspended/pending restaurant cannot accept orders
        if restaurant.approval_status != 'APPROVED':
            return Response({
                'success': False,
                'message': f"Cannot modify operational availability: Restaurant status is {restaurant.approval_status}. Approval is required."
            }, status=status.HTTP_403_FORBIDDEN)

        action = request.data.get('action') # 'toggle_accepting' | 'toggle_open' | 'save_hours'
        
        if action == 'toggle_accepting' or 'is_accepting_orders' in request.data:
            val = request.data.get('is_accepting_orders')
            if val is not None:
                restaurant.is_accepting_orders = bool(val)
            else:
                restaurant.is_accepting_orders = not restaurant.is_accepting_orders
            restaurant.save()
            return Response({
                'success': True,
                'is_accepting_orders': restaurant.is_accepting_orders,
                'is_open': restaurant.is_open,
                'message': f"Kitchen is now {'accepting orders' if restaurant.is_accepting_orders else 'temporarily paused'}."
            })

        if action == 'toggle_open' or 'is_open' in request.data:
            val = request.data.get('is_open')
            if val is not None:
                restaurant.is_open = bool(val)
            else:
                restaurant.is_open = not restaurant.is_open
            restaurant.save()
            return Response({
                'success': True,
                'is_accepting_orders': restaurant.is_accepting_orders,
                'is_open': restaurant.is_open,
                'message': f"Kitchen is marked {'OPEN' if restaurant.is_open else 'CLOSED'}."
            })

        if action == 'save_hours' or 'hours' in request.data:
            hours_list = request.data.get('hours', [])
            for h in hours_list:
                weekday = h.get('weekday')
                if weekday is not None:
                    RestaurantOpeningHour.objects.update_or_create(
                        restaurant=restaurant,
                        weekday=weekday,
                        defaults={
                            'opening_time': h.get('opening_time', '09:00:00'),
                            'closing_time': h.get('closing_time', '23:00:00'),
                            'is_closed': bool(h.get('is_closed', False))
                        }
                    )
            return Response({'success': True, 'message': 'Weekly operating schedule saved successfully.'})

        return Response({'error': 'Invalid availability action.'}, status=status.HTTP_400_BAD_REQUEST)


# --- Business Profile & Compliance ---

class RestaurantProfileView(APIView):
    permission_classes = [IsRestaurantOwner]

    def get(self, request):
        restaurant = get_owner_restaurant(request.user)
        if not restaurant:
            return Response({'error': 'No restaurant found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(RestaurantDetailSerializer(restaurant).data)

    def patch(self, request):
        restaurant = get_owner_restaurant(request.user)
        if not restaurant:
            return Response({'error': 'No restaurant found.'}, status=status.HTTP_404_NOT_FOUND)

        errors = {}
        data = request.data

        if 'name' in data and not str(data['name']).strip():
            errors['name'] = 'Restaurant name is required.'
        if 'phone' in data and not str(data['phone']).strip():
            errors['phone'] = 'Official contact phone is required.'
        if 'email' in data and not str(data['email']).strip():
            errors['email'] = 'Business email address is required.'
        if 'address' in data and not str(data['address']).strip():
            errors['address'] = 'Commercial kitchen address is required.'
        if 'city' in data and not str(data['city']).strip():
            errors['city'] = 'City hub is required.'

        if 'estimated_delivery_time' in data:
            try:
                prep = int(data['estimated_delivery_time'])
                if prep <= 0:
                    errors['estimated_delivery_time'] = 'Preparation time must be a positive number.'
            except (ValueError, TypeError):
                errors['estimated_delivery_time'] = 'Preparation time must be a valid integer.'

        if 'minimum_order_amount' in data:
            try:
                min_order = float(data['minimum_order_amount'])
                if min_order < 0:
                    errors['minimum_order_amount'] = 'Minimum order amount cannot be negative.'
            except (ValueError, TypeError):
                errors['minimum_order_amount'] = 'Minimum order amount must be a valid number.'

        if 'delivery_fee' in data:
            try:
                fee = float(data['delivery_fee'])
                if fee < 0:
                    errors['delivery_fee'] = 'Delivery fee cannot be negative.'
            except (ValueError, TypeError):
                errors['delivery_fee'] = 'Delivery fee must be a valid number.'

        if errors:
            return Response({
                'success': False,
                'message': 'Please correct the validation errors.',
                'errors': errors
            }, status=status.HTTP_400_BAD_REQUEST)

        # Allow updating permitted operational fields
        permitted = [
            'name', 'phone', 'email', 'address', 'city', 'postal_code',
            'description', 'estimated_delivery_time', 'minimum_order_amount', 'delivery_fee'
        ]
        for field in permitted:
            if field in data:
                setattr(restaurant, field, data[field])

        restaurant.save()
        return Response({
            'success': True,
            'message': 'Restaurant profile updated successfully.',
            'restaurant': RestaurantDetailSerializer(restaurant).data
        })


# --- Earnings & Settlements ---

class RestaurantSettlementsView(APIView):
    permission_classes = [IsRestaurantOwner]

    def get(self, request):
        restaurant = get_owner_restaurant(request.user)
        if not restaurant:
            return Response({'settlements': [], 'metrics': {}}, status=status.HTTP_200_OK)

        delivered_orders = Order.objects.filter(restaurant=restaurant, status='DELIVERED')
        gross_sales = float(delivered_orders.aggregate(s=Sum('total_amount'))['s'] or 0.0)
        completed_count = delivered_orders.count()

        # Platform model: 20% platform commission, 5% GST/Taxes
        commission_rate = 0.20
        commission_amount = round(gross_sales * commission_rate, 2)
        taxes_amount = round(gross_sales * 0.05, 2)
        net_payable = round(gross_sales - commission_amount - taxes_amount, 2)

        settlements_qs = PartnerSettlement.objects.filter(
            restaurant=restaurant,
            settlement_type='RESTAURANT'
        ).order_by('-created_at')

        pending_amount = float(settlements_qs.filter(status__in=['PENDING', 'PROCESSING']).aggregate(s=Sum('net_payable'))['s'] or 0.0)
        completed_amount = float(settlements_qs.filter(status='COMPLETED').aggregate(s=Sum('net_payable'))['s'] or 0.0)

        settlement_list = [{
            'id': str(s.id),
            'settlement_reference': s.settlement_reference,
            'period_start': s.period_start,
            'period_end': s.period_end,
            'orders_count': s.orders_count,
            'gross_amount': float(s.gross_amount),
            'commission_deductions': float(s.commission_deductions),
            'tax_deductions': float(s.tax_deductions),
            'cod_collected': float(s.cod_collected),
            'net_payable': float(s.net_payable),
            'status': s.status,
            'payout_method': s.payout_method,
            'utr_number': s.utr_number,
            'processed_at': s.processed_at,
            'created_at': s.created_at,
        } for s in settlements_qs]

        return Response({
            'metrics': {
                'gross_sales': gross_sales,
                'completed_orders': completed_count,
                'commission_rate': '20%',
                'commission_amount': commission_amount,
                'taxes_amount': taxes_amount,
                'net_payable': net_payable,
                'pending_settlements': pending_amount,
                'completed_payouts': completed_amount,
            },
            'settlements': settlement_list
        }, status=status.HTTP_200_OK)


# --- Customer Reviews ---

class RestaurantReviewsView(APIView):
    permission_classes = [IsRestaurantOwner]

    def get(self, request):
        restaurant = get_owner_restaurant(request.user)
        if not restaurant:
            return Response({'reviews': [], 'metrics': {}}, status=status.HTTP_200_OK)

        reviews_qs = Review.objects.filter(restaurant=restaurant).select_related('customer', 'order').order_by('-created_at')
        total = reviews_qs.count()
        avg_rating = float(restaurant.rating) if restaurant.rating else 0.0

        distribution = {
            '5': reviews_qs.filter(rating=5).count(),
            '4': reviews_qs.filter(rating=4).count(),
            '3': reviews_qs.filter(rating=3).count(),
            '2': reviews_qs.filter(rating=2).count(),
            '1': reviews_qs.filter(rating=1).count(),
        }

        review_items = [{
            'id': str(r.id),
            'customer_name': r.customer.get_full_name() or 'Verified Customer',
            'rating': r.rating,
            'comment': r.comment,
            'order_number': r.order.order_number if r.order else '',
            'created_at': r.created_at,
        } for r in reviews_qs]

        return Response({
            'metrics': {
                'average_rating': avg_rating,
                'total_reviews': total,
                'distribution': distribution,
            },
            'reviews': review_items
        }, status=status.HTTP_200_OK)



