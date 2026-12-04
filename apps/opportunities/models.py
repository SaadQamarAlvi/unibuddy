from django.conf import settings
from django.db import models

from apps.core.models import Department, University


class Opportunity(models.Model):
    class OpportunityType(models.TextChoices):
        INTERNSHIP = "INTERNSHIP", "Internship"
        PART_TIME = "PART_TIME", "Part-Time Job"
        GRADUATE_JOB = "GRADUATE_JOB", "Graduate / Entry-Level Role"

    class WorkMode(models.TextChoices):
        ONSITE = "ONSITE", "On-site"
        HYBRID = "HYBRID", "Hybrid"
        REMOTE = "REMOTE", "Remote"

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        CLOSED = "CLOSED", "Closed"

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="opportunities",
    )
    university = models.ForeignKey(
        University,
        on_delete=models.CASCADE,
        related_name="opportunities",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="opportunities",
    )
    opportunity_type = models.CharField(
        max_length=16,
        choices=OpportunityType.choices,
        default=OpportunityType.INTERNSHIP,
        db_index=True,
    )
    work_mode = models.CharField(
        max_length=10,
        choices=WorkMode.choices,
        default=WorkMode.ONSITE,
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )
    title = models.CharField(max_length=200)
    organization_name = models.CharField(max_length=160)
    location_text = models.CharField(max_length=160, blank=True)
    eligibility_text = models.CharField(max_length=200, blank=True)
    description = models.TextField()
    application_deadline = models.DateField(null=True, blank=True)
    application_url = models.URLField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["opportunity_type", "status", "-created_at"]),
            models.Index(fields=["university", "status", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.title} @ {self.organization_name}"