from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .admin_views import (
    AdminDashboardMetricsView, AdminUsersListView, AdminUserStatusUpdateView,
    AdminRestaurantsListView, AdminRestaurantApproveView, AdminRestaurantRejectView,
    AdminRestaurantStatusUpdateView,
    AdminDeliveryPartnersListView, AdminDeliveryPartnerVerifyView,
    AdminDeliveryPartnerStatusUpdateView,
    AdminOrdersListView, AdminOrderStatusUpdateView,
    AdminPaymentsListView, AdminRefundsListView,
    AdminRefundApproveView, AdminRefundRejectView,
    AdminReportsView,
    AdminServiceablePincodeViewSet, AdminAuditLogsListView,
    AdminSettlementsListView, AdminSettlementStatusUpdateView,
    AdminSupportTicketsListView, AdminSupportTicketStatusUpdateView,
    AdminCouponsListView, AdminCouponCreateView, AdminCouponToggleView,
    AdminNotificationsListView, AdminNotificationBroadcastView,
    AdminStaffUsersListView, AdminStaffUserRoleUpdateView,
    AdminSystemHealthView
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
    path('restaurants/<uuid:pk>/status/', AdminRestaurantStatusUpdateView.as_view(), name='admin_restaurant_status'),
    path('delivery-partners/', AdminDeliveryPartnersListView.as_view(), name='admin_delivery_partners'),
    path('delivery-partners/<uuid:pk>/verify/', AdminDeliveryPartnerVerifyView.as_view(), name='admin_driver_verify'),
    path('delivery-partners/<uuid:pk>/status/', AdminDeliveryPartnerStatusUpdateView.as_view(), name='admin_driver_status'),
    path('orders/', AdminOrdersListView.as_view(), name='admin_orders'),
    path('orders/<uuid:pk>/status/', AdminOrderStatusUpdateView.as_view(), name='admin_order_status'),
    path('payments/', AdminPaymentsListView.as_view(), name='admin_payments'),
    path('refunds/', AdminRefundsListView.as_view(), name='admin_refunds'),
    path('refunds/<uuid:pk>/approve/', AdminRefundApproveView.as_view(), name='admin_refund_approve'),
    path('refunds/<uuid:pk>/reject/', AdminRefundRejectView.as_view(), name='admin_refund_reject'),
    path('reports/', AdminReportsView.as_view(), name='admin_reports'),
    path('audit-logs/', AdminAuditLogsListView.as_view(), name='admin_audit_logs'),
    path('settlements/', AdminSettlementsListView.as_view(), name='admin_settlements'),
    path('settlements/<uuid:pk>/status/', AdminSettlementStatusUpdateView.as_view(), name='admin_settlement_status'),
    path('support/tickets/', AdminSupportTicketsListView.as_view(), name='admin_support_tickets'),
    path('support/tickets/<uuid:pk>/status/', AdminSupportTicketStatusUpdateView.as_view(), name='admin_support_ticket_status'),
    path('coupons/', AdminCouponsListView.as_view(), name='admin_coupons'),
    path('coupons/create/', AdminCouponCreateView.as_view(), name='admin_coupon_create'),
    path('coupons/<uuid:pk>/toggle/', AdminCouponToggleView.as_view(), name='admin_coupon_toggle'),
    path('notifications/', AdminNotificationsListView.as_view(), name='admin_notifications'),
    path('notifications/broadcast/', AdminNotificationBroadcastView.as_view(), name='admin_notification_broadcast'),
    path('staff/', AdminStaffUsersListView.as_view(), name='admin_staff_users'),
    path('staff/<uuid:pk>/role/', AdminStaffUserRoleUpdateView.as_view(), name='admin_staff_user_role'),
    path('system-health/', AdminSystemHealthView.as_view(), name='admin_system_health'),
    path('', include(router.urls)),
]
