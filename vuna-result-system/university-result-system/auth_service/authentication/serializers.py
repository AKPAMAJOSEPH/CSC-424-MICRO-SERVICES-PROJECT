"""
Serializers for User Registration, Login, and Profile management.
Includes input validation and secure password handling.
"""
import re

from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Handles user registration with input validation.
    Password is write-only and hashed via Django's set_password().
    """
    password = serializers.CharField(
        write_only=True, min_length=8, max_length=128,
        style={'input_type': 'password'},
        help_text='Minimum 8 characters with at least one uppercase, '
                  'one lowercase, and one digit.'
    )
    password_confirm = serializers.CharField(
        write_only=True, style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name',
            'password', 'password_confirm',
            'role', 'matric_number', 'staff_id', 'department',
        ]
        read_only_fields = ['id']

    def validate_email(self, value):
        """Normalize and validate email."""
        return value.lower().strip()

    def validate_password(self, value):
        """Enforce password complexity rules."""
        if not re.search(r'[A-Z]', value):
            raise serializers.ValidationError(
                'Password must contain at least one uppercase letter.'
            )
        if not re.search(r'[a-z]', value):
            raise serializers.ValidationError(
                'Password must contain at least one lowercase letter.'
            )
        if not re.search(r'\d', value):
            raise serializers.ValidationError(
                'Password must contain at least one digit.'
            )
        return value

    def validate(self, attrs):
        """Cross-field validation."""
        if attrs['password'] != attrs.pop('password_confirm'):
            raise serializers.ValidationError(
                {'password_confirm': 'Passwords do not match.'}
            )
        # Students must provide matric_number
        role = attrs.get('role', User.Role.STUDENT)
        if role == User.Role.STUDENT and not attrs.get('matric_number'):
            raise serializers.ValidationError(
                {'matric_number': 'Matric number is required for students.'}
            )
        # Lecturers/Admins must provide staff_id
        if role in (User.Role.LECTURER, User.Role.ADMIN) and not attrs.get('staff_id'):
            raise serializers.ValidationError(
                {'staff_id': 'Staff ID is required for lecturers and admins.'}
            )
        return attrs

    def create(self, validated_data):
        """Create user with hashed password."""
        return User.objects.create_user(**validated_data)


class UserLoginSerializer(serializers.Serializer):
    """Authenticates user and returns JWT token pair."""
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})

    def validate(self, attrs):
        email = attrs['email'].lower().strip()
        password = attrs['password']

        user = authenticate(
            request=self.context.get('request'),
            email=email, password=password
        )
        if not user:
            raise serializers.ValidationError(
                'Invalid email or password.'
            )
        if not user.is_active:
            raise serializers.ValidationError(
                'This account has been deactivated.'
            )

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        # Embed role in token claims for cross-service RBAC
        refresh['role'] = user.role
        refresh['email'] = user.email
        refresh['full_name'] = user.get_full_name()

        return {
            'user': user,
            'tokens': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            }
        }


class UserProfileSerializer(serializers.ModelSerializer):
    """Read-only user profile representation."""
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'role', 'matric_number', 'staff_id', 'department',
            'is_active', 'date_joined',
        ]
        read_only_fields = fields

    def get_full_name(self, obj):
        return obj.get_full_name()


class UserListSerializer(serializers.ModelSerializer):
    """Compact user representation for admin listing."""

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name',
            'role', 'matric_number', 'staff_id', 'department',
            'is_active', 'date_joined',
        ]
        read_only_fields = fields
