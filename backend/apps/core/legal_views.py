from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import CookieConsent

class CookieConsentView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        user = request.user if request.user.is_authenticated else None
        anon_id = request.data.get('anonymous_consent_id')
        necessary = request.data.get('necessary', True)
        functional = request.data.get('functional', False)
        analytics = request.data.get('analytics', False)
        marketing = request.data.get('marketing', False)

        consent = CookieConsent.objects.create(
            user=user,
            anonymous_consent_id=anon_id,
            necessary=necessary,
            functional=functional,
            analytics=analytics,
            marketing=marketing
        )

        return Response({
            'success': True,
            'message': 'Cookie preferences saved.',
            'preferences': {
                'necessary': consent.necessary,
                'functional': consent.functional,
                'analytics': consent.analytics,
                'marketing': consent.marketing
            }
        }, status=status.HTTP_200_OK)

