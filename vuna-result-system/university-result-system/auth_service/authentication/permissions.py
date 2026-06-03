"""
Role-Based Access Control (RBAC) Permissions.

Student  -> View own results only
Lecturer -> Upload/Edit results
Admin    -> Full system access
"""
from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Only admin users."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'admin'
        )


class IsLecturer(BasePermission):
    """Only lecturer users."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'lecturer'
        )


class IsStudent(BasePermission):
    """Only student users."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'student'
        )


class IsLecturerOrAdmin(BasePermission):
    """Lecturers or admins."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ('lecturer', 'admin')
        )


class IsOwnerOrAdmin(BasePermission):
    """Object owner or admin."""
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        return obj == request.user
