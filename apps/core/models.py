from django.db import models
from django.utils.text import slugify


class University(models.Model):
    name = models.CharField(max_length=200, unique=True)
    short_code = models.CharField(max_length=30, unique=True)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default="Pakistan")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "universities"

    def __str__(self):
        return self.name


class Department(models.Model):
    university = models.ForeignKey(
        University,
        on_delete=models.CASCADE,
        related_name="departments",
    )
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=30)
    slug = models.SlugField(max_length=160, blank=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["university", "name"],
                name="unique_department_per_university",
            )
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            short_code = ""
            if self.university_id:
                try:
                    short_code = self.university.short_code or ""
                except University.DoesNotExist:
                    short_code = ""
            base = short_code or "uni"
            self.slug = slugify(f"{base}-{self.name}")
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Category(models.Model):
    class Section(models.TextChoices):
        LOST_FOUND = "LOST_FOUND", "Lost & Found"
        STUDY = "STUDY", "Study Materials"
        EVENTS = "EVENTS", "Events & News"
        JOBS = "JOBS", "Internships & Jobs"
        ENTRY_TEST = "ENTRY_TEST", "Entry Test Papers"

    section = models.CharField(max_length=20, choices=Section.choices, db_index=True)
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["section", "name"]
        verbose_name_plural = "categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.section}-{self.name}") or f"{slugify(self.section)}-item"
            candidate = base_slug[:120]
            counter = 2
            while Category.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                suffix = f"-{counter}"
                candidate = f"{base_slug[: 120 - len(suffix)]}{suffix}"
                counter += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.get_section_display()}] {self.name}"