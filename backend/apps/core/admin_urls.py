from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .admin_views import (
    AdminDashboardMetricsView, AdminUsersListView, AdminUserStatusUpdateView,
    AdminRestaurantsListView, AdminRestaurantApproveView, AdminRestaurantRejectView,
    AdminDeliveryPartnersListView, AdminDeliveryPartnerVerifyView,
    AdminOrdersListView, AdminPaymentsListView, AdminRefundsListView,
    AdminRefundApproveView, AdminRefundRejectView, AdminServiceablePincodeViewSet,
    AdminAuditLogsListView
)

router = DefaultRouter()
router.register(r'serviceable-pincodes', AdminServiceablePincodeViewSet, basename='admin_serviceable_pincodes')

urlpatterns = [
    path('dashboard/', AdminDashboardMetricsView.as_view(), name='admin_dashboard'),
    path('users/', AdminUsersListView.as_view(), name='admin_users'),
    path('users/<uuid:pk>/status/', AdminUserStatusUpdateView.as_view(), name='admin_user_status'),
    path('restaurants/', AdminRestaurantsListView.as_view(), name='admin_restaurants'),
    path('restaurants/<uuid:pk>/approve/', AdminRestaurantApproveView.as_view(), name='admin_restaurant_approve'),
    path('restaurants/<uuid:pk>/reject/', AdminRestaurantRejectView.as_view(), name='admin_restaurant_reject'),
    path('delivery-partners/', AdminDeliveryPartnersListView.as_view(), name='admin_delivery_partners'),
    path('delivery-partners/<uuid:pk>/verify/', AdminDeliveryPartnerVerifyView.as_view(), name='admin_driver_verify'),
    path('orders/', AdminOrdersListView.as_view(), name='admin_orders'),
    path('payments/', AdminPaymentsListView.as_view(), name='admin_payments'),
    path('refunds/', AdminRefundsListView.as_view(), name='admin_refunds'),
    path('refunds/<uuid:pk>/approve/', AdminRefundApproveView.as_view(), name='admin_refund_approve'),
    path('refunds/<uuid:pk>/reject/', AdminRefundRejectView.as_view(), name='admin_refund_reject'),
    path('audit-logs/', AdminAuditLogsListView.as_view(), name='admin_audit_logs'),
    path('', include(router.urls)),
]
