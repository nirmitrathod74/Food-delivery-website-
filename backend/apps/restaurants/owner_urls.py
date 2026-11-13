from django.urls import path, include
from .views import RestaurantApplicationView, MyRestaurantsView, RestaurantOwnerDetailUpdateView
from apps.menu.views import (
    OwnerMenuCategoryListCreateView, OwnerMenuCategoryDetailView,
    OwnerFoodItemListCreateView, OwnerFoodItemDetailView, OwnerFoodItemAvailabilityToggleView
)

urlpatterns = [
    path('applications/', RestaurantApplicationView.as_view(), name='restaurant_application'),
    path('my-restaurants/', MyRestaurantsView.as_view(), name='my_restaurants'),
    path('restaurants/<uuid:pk>/', RestaurantOwnerDetailUpdateView.as_view(), name='restaurant_owner_update'),
    
    # Menu management under owner
    path('menu-categories/', OwnerMenuCategoryListCreateView.as_view(), name='owner_category_list_create'),
    path('menu-categories/<uuid:pk>/', OwnerMenuCategoryDetailView.as_view(), name='owner_category_detail'),
    path('menu-items/', OwnerFoodItemListCreateView.as_view(), name='owner_food_item_list_create'),
    path('menu-items/<uuid:pk>/', OwnerFoodItemDetailView.as_view(), name='owner_food_item_detail'),
    path('menu-items/<uuid:pk>/availability/', OwnerFoodItemAvailabilityToggleView.as_view(), name='owner_item_availability_toggle'),
]
