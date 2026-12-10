from django.urls import path
from .views import AvailableCouponsView, ValidateCouponView

urlpatterns = [
    path('available/', AvailableCouponsView.as_view(), name='available_coupons'),
    path('validate/', ValidateCouponView.as_view(), name='validate_coupon'),
]

