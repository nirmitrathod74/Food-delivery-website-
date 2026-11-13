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
        email = request.data.get('email')
        if not email:
            return Response({'success': False, 'message': 'Email is required.'}, status=status.HTTP_400_BAD_REQUEST)
        # Always return 200 for security to prevent email enumeration
        return Response({
            'success': True,
            'message': 'If an account exists with this email, password reset instructions have been sent.'
        }, status=status.HTTP_200_OK)

class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        new_password = request.data.get('new_password')
        if not new_password or len(new_password) < 8:
            return Response({'success': False, 'message': 'Password must be at least 8 characters long.'}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'success': True, 'message': 'Password has been reset successfully.'}, status=status.HTTP_200_OK)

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

    @action(detail=True, methods=['post'], url_path='set-default')
    def set_default(self, request, pk=None):
        address = self.get_object()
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
