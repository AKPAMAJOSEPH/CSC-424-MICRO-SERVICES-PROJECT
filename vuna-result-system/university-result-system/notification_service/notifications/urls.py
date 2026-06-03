from django.urls import path
from .views import NotificationListCreateView, MarkReadView, UnreadCountView, ServiceHealthView

urlpatterns = [
    path('notifications/', NotificationListCreateView.as_view(), name='notification-list-create'),
    path('notifications/<int:pk>/read/', MarkReadView.as_view(), name='notification-mark-read'),
    path('notifications/unread/', UnreadCountView.as_view(), name='notification-unread-count'),
    path('health/', ServiceHealthView.as_view(), name='health'),
]
