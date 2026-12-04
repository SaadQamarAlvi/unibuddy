import uuid
from django.conf import settings
from django.db import models


class Notification(models.Model):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    title = models.CharField(max_length=160)
    message = models.TextField(blank=True)
    target_url = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.title} -> {self.recipient}"


class NotificationPreference(models.Model):
    class EmailFrequency(models.TextChoices):
        IMMEDIATE = "IMMEDIATE", "Immediate"
        DAILY_DIGEST = "DAILY_DIGEST", "Daily Digest"
        NONE = "NONE", "None (In-App Only)"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_preference",
    )
    email_frequency = models.CharField(
        max_length=16,
        choices=EmailFrequency.choices,
        default=EmailFrequency.NONE,
    )
    notify_lost_found = models.BooleanField(default=True)
    notify_academics = models.BooleanField(default=True)
    notify_events = models.BooleanField(default=True)
    notify_opportunities = models.BooleanField(default=True)
    unsubscribe_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    def __str__(self):
        return f"Preferences for {self.user}"