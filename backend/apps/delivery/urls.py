from django.urls import path
from .views import (
    DeliveryApplicationView, DeliveryProfileView, DeliveryAvailabilityToggleView,
    AvailableAssignmentsListView, ActiveAssignmentView, AcceptAssignmentView,
    RejectAssignmentView, MarkArrivedRestaurantView, PickupOrderView,
    MarkArrivedCustomerView, UpdatePartnerLocationView, CompleteDeliveryWithOtpView,
    DeliveryHistoryView, DeliveryEarningsView, ReportIssueView, DashboardSummaryView
)

urlpatterns = [
    path('applications/', DeliveryApplicationView.as_view(), name='delivery_application'),
    path('profile/', DeliveryProfileView.as_view(), name='delivery_profile'),
    path('availability/', DeliveryAvailabilityToggleView.as_view(), name='delivery_availability'),
    path('dashboard/', DashboardSummaryView.as_view(), name='delivery_dashboard'),
    path('assignments/available/', AvailableAssignmentsListView.as_view(), name='available_assignments'),
    path('assignments/active/', ActiveAssignmentView.as_view(), name='active_assignment'),
    path('assignments/<uuid:pk>/accept/', AcceptAssignmentView.as_view(), name='accept_assignment'),
    path('assignments/<uuid:pk>/reject/', RejectAssignmentView.as_view(), name='reject_assignment'),
    path('assignments/<uuid:pk>/arrived-restaurant/', MarkArrivedRestaurantView.as_view(), name='arrived_restaurant'),
    path('assignments/<uuid:pk>/pickup/', PickupOrderView.as_view(), name='pickup_order'),
    path('assignments/<uuid:pk>/arrived-customer/', MarkArrivedCustomerView.as_view(), name='arrived_customer'),
    path('assignments/<uuid:pk>/location/', UpdatePartnerLocationView.as_view(), name='update_partner_location'),
    path('assignments/<uuid:pk>/deliver/', CompleteDeliveryWithOtpView.as_view(), name='deliver_order'),
    path('assignments/<uuid:pk>/report-issue/', ReportIssueView.as_view(), name='report_issue'),
    path('history/', DeliveryHistoryView.as_view(), name='delivery_history'),
    path('earnings/', DeliveryEarningsView.as_view(), name='delivery_earnings'),
]
