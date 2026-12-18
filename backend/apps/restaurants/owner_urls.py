from django.urls import path
from . import views
from apps.menu.views import (
    OwnerMenuCategoryListCreateView, OwnerMenuCategoryDetailView,
    OwnerFoodItemListCreateView, OwnerFoodItemDetailView, OwnerFoodItemAvailabilityToggleView
)

urlpatterns = [
    # Dashboard Overview
    path('dashboard/', views.RestaurantDashboardView.as_view(), name='owner_dashboard'),

    # Onboarding & Restaurants
    path('applications/', views.RestaurantApplicationView.as_view(), name='restaurant_application'),
    path('my-restaurants/', views.MyRestaurantsView.as_view(), name='my_restaurants'),
    path('restaurants/<uuid:pk>/', views.RestaurantOwnerDetailUpdateView.as_view(), name='restaurant_owner_update'),
    path('profile/', views.RestaurantProfileView.as_view(), name='owner_profile'),
    
    # Kitchen Availability & Operating Hours
    path('availability/', views.RestaurantAvailabilityView.as_view(), name='owner_availability'),

    # Menu management under owner
    path('menu-categories/', OwnerMenuCategoryListCreateView.as_view(), name='owner_category_list_create'),
    path('menu-categories/<uuid:pk>/', OwnerMenuCategoryDetailView.as_view(), name='owner_category_detail'),
    path('menu-items/', OwnerFoodItemListCreateView.as_view(), name='owner_food_item_list_create'),
    path('menu-items/<uuid:pk>/', OwnerFoodItemDetailView.as_view(), name='owner_food_item_detail'),
    path('menu-items/<uuid:pk>/availability/', OwnerFoodItemAvailabilityToggleView.as_view(), name='owner_item_availability_toggle'),

    # Order management under restaurant owner
    path('orders/', views.RestaurantOrdersListView.as_view(), name='owner_orders_list'),
    path('orders/<uuid:pk>/', views.RestaurantOrderDetailView.as_view(), name='owner_order_detail'),
    path('orders/<uuid:pk>/accept/', views.RestaurantOrderAcceptView.as_view(), name='owner_order_accept'),
    path('orders/<uuid:pk>/reject/', views.RestaurantOrderRejectView.as_view(), name='owner_order_reject'),
    path('orders/<uuid:pk>/preparing/', views.RestaurantOrderPreparingView.as_view(), name='owner_order_preparing'),
    path('orders/<uuid:pk>/ready/', views.RestaurantOrderReadyView.as_view(), name='owner_order_ready'),

    # Financial Settlements & Customer Reviews
    path('settlements/', views.RestaurantSettlementsView.as_view(), name='owner_settlements'),
    path('reviews/', views.RestaurantReviewsView.as_view(), name='owner_reviews'),
]
