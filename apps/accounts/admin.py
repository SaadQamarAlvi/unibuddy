from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("-created_at",)
    list_display = (
        "email",
        "full_name",
        "university",
        "department",
        "role",
        "is_verified_org",
        "is_staff",
    )
    list_filter = ("role", "is_verified_org", "university", "is_staff", "is_active")
    search_fields = ("email", "full_name", "org_name")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Profile & Campus",
            {
                "fields": (
                    "full_name",
                    "university",
                    "department",
                    "role",
                    "is_verified_org",
                    "org_name",
                )
            },
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "created_at", "updated_at")}),
    )
    readonly_fields = ("created_at", "updated_at", "last_login")

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "full_name", "password1", "password2", "role"),
            },
        ),
    )
