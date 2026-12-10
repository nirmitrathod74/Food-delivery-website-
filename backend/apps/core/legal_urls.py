from django.urls import path
from .legal_views import CookieConsentView

urlpatterns = [
    path('cookie-consent/', CookieConsentView.as_view(), name='cookie_consent'),
]

