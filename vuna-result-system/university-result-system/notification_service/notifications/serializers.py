from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'recipient_id', 'sender_id', 'notification_type', 'title', 'message', 'is_read', 'created_at']
        read_only_fields = ['id', 'created_at']


class NotificationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['recipient_id', 'notification_type', 'title', 'message']

    def validate_title(self, value):
        return value.strip()

    def validate_message(self, value):
        if len(value) > 2000:
            raise serializers.ValidationError('Message must not exceed 2000 characters.')
        return value.strip()
