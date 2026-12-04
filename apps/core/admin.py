from django.contrib import admin
from .models import Category, Department, University


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ("name", "short_code", "city", "country", "is_active")
    list_filter = ("is_active", "city", "country")
    search_fields = ("name", "short_code", "city")


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "university", "slug")
    list_filter = ("university",)
    search_fields = ("name", "code", "university__name")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "section", "slug", "is_active")
    list_filter = ("section", "is_active")
    search_fields = ("name", "slug")
