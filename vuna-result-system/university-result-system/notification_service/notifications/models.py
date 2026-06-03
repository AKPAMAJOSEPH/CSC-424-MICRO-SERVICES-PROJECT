"""Notification model for in-app notifications."""
from django.db import models


class Notification(models.Model):
    class Type(models.TextChoices):
        RESULT_UPLOADED = 'result_uploaded', 'Result Uploaded'
        RESULT_UPDATED = 'result_updated', 'Result Updated'
        ANNOUNCEMENT = 'announcement', 'Announcement'
        SYSTEM = 'system', 'System'

    recipient_id = models.IntegerField(db_index=True, help_text='User ID from Auth Service')
    sender_id = models.IntegerField(null=True, blank=True)
    notification_type = models.CharField(max_length=20, choices=Type.choices, default=Type.SYSTEM)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.notification_type}] {self.title}"
