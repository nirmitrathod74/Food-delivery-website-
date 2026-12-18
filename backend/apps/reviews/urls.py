from django.urls import path
from .views import CreateReviewView, RestaurantReviewsListView

urlpatterns = [
    path('', CreateReviewView.as_view(), name='create_review'),
    path('restaurant/<uuid:restaurant_id>/', RestaurantReviewsListView.as_view(), name='restaurant_reviews'),
]

