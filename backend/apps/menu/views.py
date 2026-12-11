from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from .models import MenuCategory, FoodItem
from .serializers import (
    MenuCategorySerializer, FoodItemListSerializer,
    FoodItemDetailSerializer, MenuCategoryWithItemsSerializer
)
from apps.restaurants.models import Restaurant
from common.permissions import IsRestaurantOwner

class ProductListView(generics.ListAPIView):
    serializer_class = FoodItemListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = FoodItem.objects.filter(
            restaurant__approval_status='APPROVED'
        ).select_related('restaurant', 'category')

        restaurant_slug = self.request.query_params.get('restaurant')
        if restaurant_slug:
            import uuid
            try:
                uuid.UUID(str(restaurant_slug))
                queryset = queryset.filter(Q(restaurant__slug=restaurant_slug) | Q(restaurant__id=restaurant_slug))
            except (ValueError, AttributeError, TypeError):
                queryset = queryset.filter(restaurant__slug=restaurant_slug)

        category_id = self.request.query_params.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        is_veg = self.request.query_params.get('is_vegetarian')
        if is_veg is not None:
            queryset = queryset.filter(is_vegetarian=(is_veg.lower() == 'true'))

        is_vegan = self.request.query_params.get('is_vegan')
        if is_vegan is not None:
            queryset = queryset.filter(is_vegan=(is_vegan.lower() == 'true'))

        min_price = self.request.query_params.get('min_price')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)

        max_price = self.request.query_params.get('max_price')
        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(Q(name__icontains=search) | Q(description__icontains=search))

        is_available = self.request.query_params.get('is_available')
        if is_available is not None:
            queryset = queryset.filter(is_available=(is_available.lower() == 'true'))

        ordering = self.request.query_params.get('ordering', 'name')
        if ordering in ['price', '-price', 'name', '-name', 'preparation_time']:
            queryset = queryset.order_by(ordering)

        return queryset

class ProductDetailView(generics.RetrieveAPIView):
    serializer_class = FoodItemDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        return FoodItem.objects.filter(
            restaurant__approval_status='APPROVED'
        ).select_related('restaurant', 'category')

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
        except FoodItem.DoesNotExist:
            from django.http import Http404
            raise Http404("Product not found")

class CategoryListView(generics.ListAPIView):
    serializer_class = MenuCategorySerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = MenuCategory.objects.filter(is_active=True, restaurant__approval_status='APPROVED')
        restaurant_slug = self.request.query_params.get('restaurant')
        if restaurant_slug:
            import uuid
            try:
                uuid.UUID(str(restaurant_slug))
                queryset = queryset.filter(Q(restaurant__slug=restaurant_slug) | Q(restaurant__id=restaurant_slug))
            except (ValueError, AttributeError, TypeError):
                queryset = queryset.filter(restaurant__slug=restaurant_slug)
        return queryset

class CategoryDetailView(generics.RetrieveAPIView):
    serializer_class = MenuCategoryWithItemsSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'pk'
    queryset = MenuCategory.objects.filter(is_active=True)

# --- Owner Menu Management ---

class OwnerMenuCategoryListCreateView(generics.ListCreateAPIView):
    serializer_class = MenuCategorySerializer
    permission_classes = [IsRestaurantOwner]

    def get_queryset(self):
        qs = MenuCategory.objects.filter(restaurant__owner=self.request.user)
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)
        return qs

    def perform_create(self, serializer):
        restaurant_id = self.request.data.get('restaurant')
        if restaurant_id:
            restaurant = Restaurant.objects.filter(id=restaurant_id, owner=self.request.user).first()
        else:
            restaurant = Restaurant.objects.filter(owner=self.request.user).first()
        if not restaurant:
            raise serializers.ValidationError({"restaurant": "No restaurant owned by this partner."})
        serializer.save(restaurant=restaurant)

class OwnerMenuCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = MenuCategorySerializer
    permission_classes = [IsRestaurantOwner]

    def get_queryset(self):
        return MenuCategory.objects.filter(restaurant__owner=self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.items.count() > 0:
            return Response(
                {"error": f"Cannot delete category '{instance.name}' because it contains {instance.items.count()} dishes. Please reassign or delete the dishes first."},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)

class OwnerFoodItemListCreateView(generics.ListCreateAPIView):
    serializer_class = FoodItemDetailSerializer
    permission_classes = [IsRestaurantOwner]

    def get_queryset(self):
        qs = FoodItem.objects.filter(restaurant__owner=self.request.user).select_related('category', 'restaurant')
        category_id = self.request.query_params.get('category_id')
        if category_id:
            qs = qs.filter(category_id=category_id)
        is_available = self.request.query_params.get('is_available')
        if is_available is not None:
            if is_available.lower() == 'true':
                qs = qs.filter(is_available=True)
            elif is_available.lower() == 'false':
                qs = qs.filter(is_available=False)
        search = self.request.query_params.get('search', '').strip()
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(description__icontains=search))
        return qs

    def perform_create(self, serializer):
        restaurant_id = self.request.data.get('restaurant')
        if restaurant_id:
            restaurant = Restaurant.objects.filter(id=restaurant_id, owner=self.request.user).first()
        else:
            restaurant = Restaurant.objects.filter(owner=self.request.user).first()
        if not restaurant:
            raise serializers.ValidationError({"restaurant": "No restaurant owned by this partner."})
        serializer.save(restaurant=restaurant)

class OwnerFoodItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = FoodItemDetailSerializer
    permission_classes = [IsRestaurantOwner]

    def get_queryset(self):
        return FoodItem.objects.filter(restaurant__owner=self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        # Protect historical orders
        if hasattr(instance, 'orderitem_set') and instance.orderitem_set.exists():
            instance.is_available = False
            instance.save()
            return Response({"success": True, "message": "Dish has historical order records and has been archived (marked out of stock)."}, status=status.HTTP_200_OK)
        return super().destroy(request, *args, **kwargs)

class OwnerFoodItemAvailabilityToggleView(APIView):
    permission_classes = [IsRestaurantOwner]

    def post(self, request, pk):
        item = FoodItem.objects.filter(id=pk, restaurant__owner=request.user).first()
        if not item:
            return Response({'success': False, 'message': 'Food item not found.'}, status=status.HTTP_404_NOT_FOUND)
        
        item.is_available = not item.is_available
        item.save()
        return Response({
            'success': True,
            'is_available': item.is_available,
            'message': f"Item is now {'In Stock' if item.is_available else 'Out of Stock'}."
        }, status=status.HTTP_200_OK)

