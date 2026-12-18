from django.urls import path
from .views import InitiatePaymentView, CompleteMockPaymentView, RefundRequestView

urlpatterns = [
    path('orders/<uuid:order_id>/initiate/', InitiatePaymentView.as_view(), name='initiate_payment'),
    path('mock/complete/', CompleteMockPaymentView.as_view(), name='complete_mock_payment'),
    path('<uuid:pk>/refund-request/', RefundRequestView.as_view(), name='refund_request'),
]

