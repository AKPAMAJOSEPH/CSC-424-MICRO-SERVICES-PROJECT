"""
Cross-Service JWT Authentication.

This module validates JWT tokens issued by the Auth Service using
the shared signing key. It extracts user identity and role claims
from the token without needing access to the Auth Service's database.

Flow:
    1. Client sends: Authorization: Bearer <access_token>
    2. This class decodes the token using the shared JWT_SECRET_KEY
    3. Extracts user_id, role, email from token claims
    4. Creates a lightweight ServiceUser object for request.user
"""
import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


class ServiceUser:
    """
    Lightweight user object constructed from JWT claims.
    Used by DRF's request.user when the result service
    validates a token independently.
    """

    def __init__(self, payload):
        self.id = payload.get('user_id')
        self.email = payload.get('email', '')
        self.role = payload.get('role', 'student')
        self.full_name = payload.get('full_name', '')
        self.is_authenticated = True

    def __str__(self):
        return f"{self.email} ({self.role})"

    @property
    def is_student(self):
        return self.role == 'student'

    @property
    def is_lecturer(self):
        return self.role == 'lecturer'

    @property
    def is_admin(self):
        return self.role == 'admin'


class JWTServiceAuthentication(BaseAuthentication):
    """
    Validates JWT tokens issued by the Auth Service.
    Uses the shared signing key (JWT_SECRET_KEY) for decoding.
    """

    def authenticate(self, request):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return None

        token = auth_header.split(' ')[1]

        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM],
            )
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Access token has expired.')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid access token.')

        # Verify this is an access token, not a refresh token
        if payload.get('token_type') != 'access':
            raise AuthenticationFailed('Invalid token type. Use an access token.')

        user = ServiceUser(payload)
        return (user, token)

    def authenticate_header(self, request):
        return 'Bearer'
