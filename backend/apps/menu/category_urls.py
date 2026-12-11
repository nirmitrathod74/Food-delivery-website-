from django.urls import path
from .views import CategoryListView, CategoryDetailView

urlpatterns = [
    path('', CategoryListView.as_view(), name='category_list'),
    path('<uuid:pk>/', CategoryDetailView.as_view(), name='category_detail'),
]

