from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView, LoginView, LogoutView, MeView,
    PasswordResetRequestView, PasswordResetConfirmView,
    EmailVerifyView, DeleteAccountView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('me/', MeView.as_view(), name='me'),
    path('password/reset/', PasswordResetRequestView.as_view(), name='password_reset'),
    path('password-reset/', PasswordResetRequestView.as_view(), name='password_reset_alias'),
    path('password/reset/confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('password-reset-confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm_alias'),
    path('email/verify/', EmailVerifyView.as_view(), name='email_verify'),
    path('delete-account/', DeleteAccountView.as_view(), name='delete_account'),
]

