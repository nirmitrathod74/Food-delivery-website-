from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from .models import Restaurant, Cuisine, RestaurantCuisine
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
        try:
            return self.get_queryset().get(Q(slug=lookup) | Q(id=lookup))
        except Exception:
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
    permission_classes = [permissions.IsAuthenticated]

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
