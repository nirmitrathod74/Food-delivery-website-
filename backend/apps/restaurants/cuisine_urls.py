from django.urls import path
from .views import CuisineListView

urlpatterns = [
    path('', CuisineListView.as_view(), name='cuisine_list'),
]

