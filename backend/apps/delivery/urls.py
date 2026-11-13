from django.urls import path
from .views import (
    DeliveryApplicationView, DeliveryProfileView, DeliveryAvailabilityToggleView,
    AvailableAssignmentsListView, ActiveAssignmentView, AcceptAssignmentView,
    RejectAssignmentView, PickupOrderView, UpdatePartnerLocationView,
    CompleteDeliveryWithOtpView, DeliveryHistoryView, DeliveryEarningsView
)

urlpatterns = [
    path('applications/', DeliveryApplicationView.as_view(), name='delivery_application'),
    path('profile/', DeliveryProfileView.as_view(), name='delivery_profile'),
    path('availability/', DeliveryAvailabilityToggleView.as_view(), name='delivery_availability'),
    path('assignments/available/', AvailableAssignmentsListView.as_view(), name='available_assignments'),
    path('assignments/active/', ActiveAssignmentView.as_view(), name='active_assignment'),
    path('assignments/<uuid:pk>/accept/', AcceptAssignmentView.as_view(), name='accept_assignment'),
    path('assignments/<uuid:pk>/reject/', RejectAssignmentView.as_view(), name='reject_assignment'),
    path('assignments/<uuid:pk>/pickup/', PickupOrderView.as_view(), name='pickup_order'),
    path('assignments/<uuid:pk>/location/', UpdatePartnerLocationView.as_view(), name='update_partner_location'),
    path('assignments/<uuid:pk>/deliver/', CompleteDeliveryWithOtpView.as_view(), name='deliver_order'),
    path('history/', DeliveryHistoryView.as_view(), name='delivery_history'),
    path('earnings/', DeliveryEarningsView.as_view(), name='delivery_earnings'),
]
