"""
Root URL Configuration for BiteMint
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

def root_health_view(request):
    return JsonResponse({
        'status': 'healthy',
        'service': 'BiteMint Food Delivery Platform API',
        'version': '1.0.0',
        'endpoints': {
            'auth': '/api/v1/auth/login/',
            'docs': '/api/docs/',
            'schema': '/api/schema/'
        }
    })

api_v1_patterns = [
    path('health/', root_health_view, name='api_v1_health'),
    path('auth/', include('apps.accounts.urls')),
    path('addresses/', include('apps.accounts.address_urls')),
    path('serviceability/', include('apps.accounts.serviceability_urls')),
    path('restaurants/', include('apps.restaurants.urls')),
    path('restaurant/', include('apps.restaurants.owner_urls')),
    path('products/', include('apps.menu.product_urls')),
    path('categories/', include('apps.menu.category_urls')),
    path('cuisines/', include('apps.restaurants.cuisine_urls')),
    path('search/', include('apps.restaurants.search_urls')),
    path('cart/', include('apps.cart.urls')),
    path('checkout/', include('apps.cart.checkout_urls')),
    path('orders/', include('apps.orders.urls')),
    path('payments/', include('apps.payments.urls')),
    path('delivery/', include('apps.delivery.urls')),
    path('coupons/', include('apps.coupons.urls')),
    path('reviews/', include('apps.reviews.urls')),
    path('notifications/', include('apps.notifications.urls')),
    path('support/', include('apps.support.urls')),
    path('contact/', include('apps.support.contact_urls')),
    path('admin/', include('apps.core.admin_urls')),
    path('legal/', include('apps.core.legal_urls')),
]

urlpatterns = [
    path('', root_health_view, name='root_health'),
    path('health/', root_health_view, name='health_check'),
    path('django-admin/', admin.site.urls),
    path('api/v1/', include(api_v1_patterns)),
    
    # OpenAPI Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

