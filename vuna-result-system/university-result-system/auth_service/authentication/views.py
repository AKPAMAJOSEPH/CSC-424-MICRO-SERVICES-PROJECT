"""
Auth & User Management API Views.

Endpoints:
    POST   /api/register/       - Register a new user
    POST   /api/login/          - Authenticate and receive JWT tokens
    POST   /api/token/refresh/  - Refresh an expired access token
    GET    /api/profile/        - Get authenticated user's profile
    GET    /api/users/          - List all users (Admin only)
    GET    /api/users/<id>/     - Retrieve a specific user (Admin only)
    DELETE /api/users/<id>/     - Deactivate a user (Admin only)
"""
from rest_framework import status, generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenRefreshView

from .models import User
from .permissions import IsAdmin
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserProfileSerializer,
    UserListSerializer,
)


class RegisterView(APIView):
    """
    POST /api/register/
    Public endpoint. Registers a new user with hashed password.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                'success': True,
                'message': 'User registered successfully.',
                'data': {
                    'id': user.id,
                    'email': user.email,
                    'role': user.role,
                    'full_name': user.get_full_name(),
                },
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """
    POST /api/login/
    Public endpoint. Returns access + refresh JWT tokens.
    Role is embedded in the token claims for cross-service RBAC.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(
            data=request.data, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        user = data['user']
        return Response(
            {
                'success': True,
                'message': 'Login successful.',
                'data': {
                    'user': {
                        'id': user.id,
                        'email': user.email,
                        'role': user.role,
                        'full_name': user.get_full_name(),
                    },
                    'tokens': data['tokens'],
                },
            },
            status=status.HTTP_200_OK,
        )


class ProfileView(APIView):
    """
    GET /api/profile/
    Protected endpoint. Returns the authenticated user's profile.
    Requires: Authorization: Bearer <access_token>
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(
            {
                'success': True,
                'data': serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class UserListView(generics.ListAPIView):
    """
    GET /api/users/
    Admin-only endpoint. Lists all users with pagination.
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = UserListSerializer
    queryset = User.objects.all()

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response(
            {
                'success': True,
                'count': len(response.data),
                'data': response.data,
            },
            status=status.HTTP_200_OK,
        )


class UserDetailView(APIView):
    """
    GET    /api/users/<id>/  - Admin retrieves any user
    DELETE /api/users/<id>/  - Admin deactivates a user (soft delete)
    """
    permission_classes = [IsAuthenticated, IsAdmin]

    def get_object(self, pk):
        try:
            return User.objects.get(pk=pk)
        except User.DoesNotExist:
            return None

    def get(self, request, pk):
        user = self.get_object(pk)
        if not user:
            return Response(
                {'success': False, 'errors': {'detail': 'User not found.'}},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = UserProfileSerializer(user)
        return Response(
            {'success': True, 'data': serializer.data},
            status=status.HTTP_200_OK,
        )

    def delete(self, request, pk):
        user = self.get_object(pk)
        if not user:
            return Response(
                {'success': False, 'errors': {'detail': 'User not found.'}},
                status=status.HTTP_404_NOT_FOUND,
            )
        user.is_active = False
        user.save()
        return Response(
            {'success': True, 'message': 'User deactivated successfully.'},
            status=status.HTTP_200_OK,
        )


class CustomTokenRefreshView(TokenRefreshView):
    """
    POST /api/token/refresh/
    Public endpoint. Accepts a refresh token and returns a new access token.
    """
    pass


class ServiceHealthView(APIView):
    """GET /api/health/ - Service health check."""
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {'status': 'healthy', 'service': 'auth_service'},
            status=status.HTTP_200_OK,
        )
