"""
RBAC Permissions for the Result Management Service.
Uses role claims from the JWT token (via ServiceUser).
"""
from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Admin-only access."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'admin'


class IsLecturer(BasePermission):
    """Lecturer-only access."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'lecturer'


class IsStudent(BasePermission):
    """Student-only access."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'student'


class IsLecturerOrAdmin(BasePermission):
    """Lecturers and admins."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ('lecturer', 'admin')
        )


class CanManageResults(BasePermission):
    """
    Lecturers can manage results for courses assigned to them.
    Admins can manage all results.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.role in ('lecturer', 'admin')

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        # Lecturers can only manage results for their own courses
        if hasattr(obj, 'course'):
            return obj.course.lecturer_id == request.user.id
        if hasattr(obj, 'lecturer_id'):
            return obj.lecturer_id == request.user.id
        return False
