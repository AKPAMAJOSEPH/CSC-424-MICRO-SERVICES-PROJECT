"""Cross-service JWT authentication for the Notification Service."""
import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


class ServiceUser:
    def __init__(self, payload):
        self.id = payload.get('user_id')
        self.email = payload.get('email', '')
        self.role = payload.get('role', 'student')
        self.full_name = payload.get('full_name', '')
        self.is_authenticated = True

    def __str__(self):
        return f"{self.email} ({self.role})"


class JWTServiceAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return None
        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Access token has expired.')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid access token.')
        if payload.get('token_type') != 'access':
            raise AuthenticationFailed('Invalid token type.')
        return (ServiceUser(payload), token)

    def authenticate_header(self, request):
        return 'Bearer'
