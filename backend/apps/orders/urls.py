from django.urls import path
from .views import (
    OrderListView, ActiveOrdersListView, OrderDetailView,
    CreateOrderView, CancelOrderView, OrderTrackingView, OrderTimelineView
)

urlpatterns = [
    path('', OrderListView.as_view(), name='order_list'),
    path('active/', ActiveOrdersListView.as_view(), name='active_orders'),
    path('create/', CreateOrderView.as_view(), name='create_order'),
    path('<uuid:pk>/', OrderDetailView.as_view(), name='order_detail'),
    path('<uuid:pk>/cancel/', CancelOrderView.as_view(), name='cancel_order'),
    path('<uuid:pk>/tracking/', OrderTrackingView.as_view(), name='order_tracking'),
    path('<uuid:pk>/timeline/', OrderTimelineView.as_view(), name='order_timeline'),
]

