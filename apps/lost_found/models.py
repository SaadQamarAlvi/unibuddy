from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.core.models import Category, Department, University


def validate_lost_found_image(image):
    max_bytes = 5 * 1024 * 1024
    if image.size > max_bytes:
        raise ValidationError("Image file size must be 5 MB or smaller.")

    allowed_extensions = (".jpg", ".jpeg", ".png", ".webp")
    name_lower = (image.name or "").lower()
    if not name_lower.endswith(allowed_extensions):
        raise ValidationError("Only JPG, JPEG, PNG, and WEBP images are allowed.")


class LostItem(models.Model):
    class ItemType(models.TextChoices):
        LOST = "LOST", "Lost"
        FOUND = "FOUND", "Found"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        RESOLVED = "RESOLVED", "Resolved"
        ARCHIVED = "ARCHIVED", "Archived"

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lost_found_items",
    )
    university = models.ForeignKey(
        University,
        on_delete=models.CASCADE,
        related_name="lost_found_items",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="lost_found_items",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={"section": Category.Section.LOST_FOUND},
        related_name="lost_found_items",
    )
    item_type = models.CharField(
        max_length=10,
        choices=ItemType.choices,
        default=ItemType.LOST,
        db_index=True,
    )
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )
    title = models.CharField(max_length=180)
    description = models.TextField()
    location_text = models.CharField(max_length=180)
    event_date = models.DateField(help_text="Date the item was lost or found")
    image = models.ImageField(
        upload_to="lost_found/%Y/%m/",
        blank=True,
        null=True,
        validators=[validate_lost_found_image],
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["item_type", "status", "-created_at"]),
            models.Index(fields=["university", "status", "-created_at"]),
        ]

    def mark_resolved(self):
        self.status = self.Status.RESOLVED
        self.resolved_at = timezone.now()
        self.save(update_fields=["status", "resolved_at", "updated_at"])

    def mark_reopened(self):
        self.status = self.Status.ACTIVE
        self.resolved_at = None
        self.save(update_fields=["status", "resolved_at", "updated_at"])

    def __str__(self):
        return f"[{self.get_item_type_display()}] {self.title}"


class LostItemClaim(models.Model):
    item = models.ForeignKey(
        LostItem,
        on_delete=models.CASCADE,
        related_name="claims",
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lost_found_claims_sent",
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="lost_found_claims_received",
    )
    parent_claim = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="replies",
    )
    message = models.TextField(
        help_text="Share identifying details or how to coordinate safely on campus."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        if self.recipient:
            return f"Reply to {self.recipient.get_display_name()} on '{self.item.title}'"
        return f"Relay on '{self.item.title}' by {self.sender.get_display_name()}"