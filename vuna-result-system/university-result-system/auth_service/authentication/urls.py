"""Authentication & User Management URL routes."""
from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    ProfileView,
    UserListView,
    UserDetailView,
    CustomTokenRefreshView,
    ServiceHealthView,
)

urlpatterns = [
    # Public endpoints
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('token/refresh/', CustomTokenRefreshView.as_view(), name='token-refresh'),

    # Protected endpoints
    path('profile/', ProfileView.as_view(), name='profile'),

    # Admin-only user management
    path('users/', UserListView.as_view(), name='user-list'),
    path('users/<int:pk>/', UserDetailView.as_view(), name='user-detail'),

    # Health check
    path('health/', ServiceHealthView.as_view(), name='health'),
]
