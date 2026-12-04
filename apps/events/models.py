from django.conf import settings
from django.db import models

from apps.core.models import Category, Department, University


class CampusEvent(models.Model):
    class Kind(models.TextChoices):
        EVENT = "EVENT", "Campus Event / Seminar"
        NEWS = "NEWS", "University News / Notice"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ARCHIVED = "ARCHIVED", "Archived"

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="campus_events",
    )
    university = models.ForeignKey(
        University,
        on_delete=models.CASCADE,
        related_name="campus_events",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="campus_events",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="campus_events",
    )
    kind = models.CharField(
        max_length=10,
        choices=Kind.choices,
        default=Kind.EVENT,
        db_index=True,
    )
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )
    title = models.CharField(max_length=200)
    summary = models.TextField()
    venue = models.CharField(max_length=180, blank=True)
    event_date = models.DateField(null=True, blank=True)
    start_time = models.TimeField(null=True, blank=True)
    registration_url = models.URLField(blank=True)
    is_official_or_society = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["kind", "status", "-created_at"]),
            models.Index(fields=["university", "status", "-created_at"]),
        ]

    def __str__(self):
        return f"[{self.get_kind_display()}] {self.title}"