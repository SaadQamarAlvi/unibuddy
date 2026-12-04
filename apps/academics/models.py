from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import Category, Department, University


def validate_study_file(file_obj):
    max_bytes = 15 * 1024 * 1024  # 15 MB
    if file_obj.size > max_bytes:
        raise ValidationError("Uploaded file size must be 15 MB or smaller.")

    allowed_extensions = (".pdf", ".doc", ".docx", ".ppt", ".pptx", ".txt")
    name_lower = (file_obj.name or "").lower()
    if not name_lower.endswith(allowed_extensions):
        raise ValidationError(
            "Allowed document formats: PDF, DOC, DOCX, PPT, PPTX, or TXT."
        )


class StudyResource(models.Model):
    class Scope(models.TextChoices):
        COURSE_STUDY = "COURSE_STUDY", "Study Material & Past Paper"
        ENTRY_TEST = "ENTRY_TEST", "Entry Test Paper"

    class ResourceType(models.TextChoices):
        NOTES = "NOTES", "Notes"
        SLIDES = "SLIDES", "Slides"
        STUDY_GUIDE = "STUDY_GUIDE", "Study Guide"
        PAST_PAPER = "PAST_PAPER", "Past Paper"
        SAMPLE_PAPER = "SAMPLE_PAPER", "Sample Paper"
        PRACTICE_SET = "PRACTICE_SET", "Practice Set"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        HIDDEN = "HIDDEN", "Hidden"
        ARCHIVED = "ARCHIVED", "Archived"

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="study_resources",
    )
    university = models.ForeignKey(
        University,
        on_delete=models.CASCADE,
        related_name="study_resources",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="study_resources",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="study_resources",
    )
    scope = models.CharField(
        max_length=16,
        choices=Scope.choices,
        default=Scope.COURSE_STUDY,
        db_index=True,
    )
    resource_type = models.CharField(
        max_length=16,
        choices=ResourceType.choices,
        default=ResourceType.NOTES,
        db_index=True,
    )
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    degree_program = models.CharField(
        max_length=60,
        blank=True,
        help_text="e.g., BSCS, BSSE, BBA",
    )
    semester = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Semester number (1–8)",
    )
    subject_name = models.CharField(
        max_length=140,
        blank=True,
        help_text="e.g., Data Structures, Operating Systems",
    )

    target_university_name = models.CharField(
        max_length=160,
        blank=True,
        help_text="e.g., NUST, FAST, UET",
    )
    program_name = models.CharField(
        max_length=140,
        blank=True,
        help_text="e.g., Computing, Engineering",
    )
    test_name = models.CharField(
        max_length=120,
        blank=True,
        help_text="e.g., NET, FAST Entry Test, ECAT",
    )

    resource_year = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Year of paper or material, e.g., 2025",
    )
    file = models.FileField(
        upload_to="academics/%Y/%m/",
        blank=True,
        null=True,
        validators=[validate_study_file],
    )
    external_url = models.URLField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["scope", "status", "-created_at"]),
            models.Index(fields=["university", "scope", "-created_at"]),
        ]

    def clean(self):
        super().clean()
        if not self.file and not self.external_url:
            raise ValidationError(
                "Please upload a study document or provide a valid external resource link."
            )

    def __str__(self):
        return f"[{self.get_resource_type_display()}] {self.title}"