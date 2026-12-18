from django.urls import path
from .views import RestaurantListView, RestaurantDetailView

urlpatterns = [
    path('', RestaurantListView.as_view(), name='restaurant_list'),
    path('<str:slug>/', RestaurantDetailView.as_view(), name='restaurant_detail'),
]

