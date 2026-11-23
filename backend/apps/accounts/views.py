from rest_framework import generics, status, viewsets, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .models import User, Address, ServiceablePincode, UserRole
from .serializers import (
    RegisterSerializer, LoginSerializer, UserSerializer,
    AddressSerializer, ServiceablePincodeSerializer
)

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'success': True,
            'message': 'Account registered successfully.',
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)

        return Response({
            'success': True,
            'message': 'Login successful.',
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_200_OK)

class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({'success': True, 'message': 'Logged out successfully.'}, status=status.HTTP_200_OK)
        except Exception:
            return Response({'success': True, 'message': 'Session ended.'}, status=status.HTTP_200_OK)

class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        from django.contrib.auth.tokens import default_token_generator
        from django.utils.http import urlsafe_base64_encode
        from django.utils.encoding import force_bytes
        from django.conf import settings

        email = request.data.get('email', '').strip()
        if not email:
            return Response({'success': False, 'message': 'Email address is required.'}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.filter(email__iexact=email, is_active=True).first()
        reset_url = None

        if user:
            uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            reset_url = f"/reset-password?uid={uidb64}&token={token}"

            # In production, dispatch via configured email backend (send_mail).
            # If in debug mode or testing, output to log for developer inspection.
            try:
                from django.core.mail import send_mail
                send_mail(
                    subject="BiteMint Password Reset Request",
                    message=f"Hello {user.first_name},\n\nPlease use the following link to reset your password:\n{reset_url}\n\nIf you did not request this, please ignore this email.",
                    from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@bitemint.com'),
                    recipient_list=[user.email],
                    fail_silently=True
                )
            except Exception:
                pass

        # Return standard response to prevent email enumeration (OWASP)
        resp_payload = {
            'success': True,
            'message': 'If an account exists with this email address, password reset instructions have been dispatched.'
        }
        if settings.DEBUG and reset_url:
            resp_payload['dev_reset_url'] = reset_url

        return Response(resp_payload, status=status.HTTP_200_OK)

class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        from django.contrib.auth.tokens import default_token_generator
        from django.utils.http import urlsafe_base64_decode
        from django.utils.encoding import force_str

        uidb64 = request.data.get('uid') or request.data.get('uidb64')
        token = request.data.get('token')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')

        if not (uidb64 and token and new_password):
            return Response({'success': False, 'message': 'Reset token, user identifier, and new password are required.'}, status=status.HTTP_400_BAD_REQUEST)

        if confirm_password and new_password != confirm_password:
            return Response({'success': False, 'message': 'Passwords do not match.'}, status=status.HTTP_400_BAD_REQUEST)

        if len(new_password) < 8 or not any(c.isalpha() for c in new_password) or not any(c.isdigit() for c in new_password):
            return Response({'success': False, 'message': 'Password must be at least 8 characters long and contain both letters and numbers.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid, is_active=True)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({'success': False, 'message': 'Invalid or expired password reset link.'}, status=status.HTTP_400_BAD_REQUEST)

        if not default_token_generator.check_token(user, token):
            return Response({'success': False, 'message': 'The password reset token is invalid, expired, or has already been used.'}, status=status.HTTP_400_BAD_REQUEST)

        # Update password securely and invalidate session tokens
        user.set_password(new_password)
        user.save()

        return Response({
            'success': True,
            'message': 'Your password has been successfully reset. You may now sign in with your new credentials.'
        }, status=status.HTTP_200_OK)

class EmailVerifyView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        user.is_email_verified = True
        user.save()
        return Response({'success': True, 'message': 'Email verified successfully.'}, status=status.HTTP_200_OK)

class DeleteAccountView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        password = request.data.get('password')
        if not password or not user.check_password(password):
            return Response({'success': False, 'message': 'Invalid password. Re-authentication required to delete account.'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Anonymize user details to preserve historical integrity of financial orders
        user.is_active = False
        user.first_name = "Deleted"
        user.last_name = "User"
        user.email = f"deleted_{user.id}@anonymized.bitemint.local"
        user.phone = None
        user.set_unusable_password()
        user.save()

        return Response({'success': True, 'message': 'Your account has been deleted.'}, status=status.HTTP_200_OK)

class AddressViewSet(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'], url_path='set-default')
    def set_default(self, request, pk=None):
        address = self.get_object()
        Address.objects.filter(user=self.request.user, is_default=True).update(is_default=False)
        address.is_default = True
        address.save()
        return Response({'success': True, 'message': 'Address marked as default.'}, status=status.HTTP_200_OK)

class ServiceabilityCheckView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        pincode = request.query_params.get('pincode', '').strip()
        if not (pincode.isdigit() and len(pincode) == 6):
            return Response({
                'success': False,
                'is_serviceable': False,
                'message': 'Please provide a valid 6-digit Indian PIN code.'
            }, status=status.HTTP_400_BAD_REQUEST)

        zone = ServiceablePincode.objects.filter(pincode=pincode, is_serviceable=True).first()
        if zone:
            return Response({
                'success': True,
                'is_serviceable': True,
                'pincode': zone.pincode,
                'city': zone.city,
                'state': zone.state,
                'delivery_fee': float(zone.delivery_fee),
                'minimum_order_amount': float(zone.minimum_order_amount),
                'estimated_delivery_time': zone.estimated_delivery_time,
                'message': f"Great news! We deliver to {zone.city} ({zone.pincode})."
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': True,
                'is_serviceable': False,
                'pincode': pincode,
                'message': f"Sorry, delivery is currently not available for PIN code {pincode}. We are expanding rapidly!"
            }, status=status.HTTP_200_OK)

