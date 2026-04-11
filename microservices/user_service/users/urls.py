from django.urls import path
from .views import UserProfileView, InternalUserDetailView

urlpatterns = [
    path('me/', UserProfileView.as_view(), name='user-profile'),
    path('internal/<int:pk>/', InternalUserDetailView.as_view(), name='internal-user-detail'),
]
