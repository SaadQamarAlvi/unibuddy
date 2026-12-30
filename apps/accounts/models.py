import hashlib
import secrets
from datetime import timedelta
from typing import TYPE_CHECKING, cast

from django.conf import settings
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone

if TYPE_CHECKING:
    pass


class UserManager(BaseUserManager["User"]):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        extra_fields.setdefault("role", User.Role.STUDENT)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", User.Role.ADMIN)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "STUDENT", "Student"
        MODERATOR = "MODERATOR", "Moderator"
        ADMIN = "ADMIN", "Administrator"
        VERIFIED_ORG = "VERIFIED_ORG", "Verified Organization / Employer"

    username = None
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150, blank=True)
    phone_number = models.CharField(max_length=20, blank=True, db_index=True)
    is_phone_verified = models.BooleanField(default=False)
    phone_verified_at = models.DateTimeField(null=True, blank=True)
    university = models.ForeignKey(
        "core.University",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
    )
    department = models.ForeignKey(
        "core.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT,
        db_index=True,
    )
    is_verified_org = models.BooleanField(default=False)
    org_name = models.CharField(max_length=180, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = cast(UserManager["User"], UserManager())  # type: ignore[assignment]

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        ordering = ["-created_at"]

    def get_display_name(self):
        if self.full_name.strip():
            return self.full_name.strip()
        return self.email.split("@")[0]

    def __str__(self):
        try:
            role_label = self.Role(self.role).label
        except ValueError:
            role_label = self.role
        return f"{self.get_display_name()} ({role_label})"


class PhoneOTP(models.Model):
    MAX_ATTEMPTS = 5
    TTL_MINUTES = 5
    RESEND_COOLDOWN_SECONDS = 60

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="phone_otps",
    )
    phone_number = models.CharField(max_length=20, db_index=True)
    code_hash = models.CharField(max_length=64)
    attempts = models.PositiveSmallIntegerField(default=0)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @staticmethod
    def hash_code(code: str) -> str:
        salted = f"{settings.SECRET_KEY}:{code}".encode("utf-8")
        return hashlib.sha256(salted).hexdigest()

    @classmethod
    def issue_for_user(cls, user, phone_number: str):
        now = timezone.now()
        code = f"{secrets.randbelow(1_000_000):06d}"
        cls.objects.filter(user=user, is_used=False).update(is_used=True)
        otp = cls.objects.create(
            user=user,
            phone_number=phone_number,
            code_hash=cls.hash_code(code),
            expires_at=now + timedelta(minutes=cls.TTL_MINUTES),
        )
        return otp, code

    @property
    def is_expired(self) -> bool:
        return timezone.now() >= self.expires_at

    def verify_code(self, code: str) -> bool:
        if self.is_used or self.is_expired or self.attempts >= self.MAX_ATTEMPTS:
            return False
        self.attempts += 1
        matched = secrets.compare_digest(self.code_hash, self.hash_code(code))
        if matched:
            self.is_used = True
            self.save(update_fields=["attempts", "is_used"])
            return True
        self.save(update_fields=["attempts"])
        return False


class EmailOTP(models.Model):
    MAX_ATTEMPTS = 5
    TTL_MINUTES = 10
    RESEND_COOLDOWN_SECONDS = 60

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="email_otps",
    )
    email = models.EmailField(db_index=True)
    code_hash = models.CharField(max_length=64)
    attempts = models.PositiveSmallIntegerField(default=0)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @staticmethod
    def hash_code(code: str) -> str:
        salted = f"{settings.SECRET_KEY}:{code}".encode("utf-8")
        return hashlib.sha256(salted).hexdigest()

    @classmethod
    def issue_for_user(cls, user, email: str | None = None):
        target_email = (email or user.email or "").strip().lower()
        now = timezone.now()
        code = f"{secrets.randbelow(1_000_000):06d}"
        cls.objects.filter(user=user, is_used=False).update(is_used=True)
        otp = cls.objects.create(
            user=user,
            email=target_email,
            code_hash=cls.hash_code(code),
            expires_at=now + timedelta(minutes=cls.TTL_MINUTES),
        )
        return otp, code

    @property
    def is_expired(self) -> bool:
        return timezone.now() >= self.expires_at

    def can_resend(self) -> bool:
        return timezone.now() >= self.created_at + timedelta(
            seconds=self.RESEND_COOLDOWN_SECONDS
        )

    def verify_code(self, code: str) -> bool:
        cleaned = (code or "").strip()
        if self.is_used or self.is_expired or self.attempts >= self.MAX_ATTEMPTS:
            return False
        self.attempts += 1
        matched = secrets.compare_digest(self.code_hash, self.hash_code(cleaned))
        if matched:
            self.is_used = True
            self.save(update_fields=["attempts", "is_used"])
            return True
        self.save(update_fields=["attempts"])
        return False