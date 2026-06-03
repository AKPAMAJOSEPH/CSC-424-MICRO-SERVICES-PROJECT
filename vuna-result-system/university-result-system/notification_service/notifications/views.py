"""
Notification API Views.

Endpoints:
    GET    /api/notifications/           - List user's notifications
    POST   /api/notifications/           - Create notification (Lecturer/Admin)
    PATCH  /api/notifications/<id>/read/ - Mark as read
    GET    /api/notifications/unread/    - Count unread notifications
"""
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Notification
from .serializers import NotificationSerializer, NotificationCreateSerializer


class NotificationListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        notifications = Notification.objects.filter(recipient_id=request.user.id)
        serializer = NotificationSerializer(notifications, many=True)
        return Response({'success': True, 'count': len(serializer.data), 'data': serializer.data})

    def post(self, request):
        if request.user.role not in ('lecturer', 'admin'):
            return Response(
                {'success': False, 'errors': {'detail': 'Only lecturers and admins can send notifications.'}},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = NotificationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(sender_id=request.user.id)
        return Response(
            {'success': True, 'message': 'Notification sent.', 'data': serializer.data},
            status=status.HTTP_201_CREATED,
        )


class MarkReadView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        try:
            notification = Notification.objects.get(pk=pk, recipient_id=request.user.id)
        except Notification.DoesNotExist:
            return Response(
                {'success': False, 'errors': {'detail': 'Notification not found.'}},
                status=status.HTTP_404_NOT_FOUND,
            )
        notification.is_read = True
        notification.save()
        return Response({'success': True, 'message': 'Marked as read.'})


class UnreadCountView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        count = Notification.objects.filter(recipient_id=request.user.id, is_read=False).count()
        return Response({'success': True, 'unread_count': count})


class ServiceHealthView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'status': 'healthy', 'service': 'notification_service'})
