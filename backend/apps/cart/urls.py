from django.urls import path
from .views import CartView, AddCartItemView, ForceAddCartItemView, UpdateCartItemView, ClearCartView

urlpatterns = [
    path('', CartView.as_view(), name='cart_detail'),
    path('items/', AddCartItemView.as_view(), name='add_cart_item'),
    path('items/force/', ForceAddCartItemView.as_view(), name='force_add_cart_item'),
    path('items/<uuid:pk>/', UpdateCartItemView.as_view(), name='update_cart_item'),
    path('clear/', ClearCartView.as_view(), name='clear_cart'),
]

