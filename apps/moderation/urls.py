from django.urls import path
from . import views

app_name = "moderation"

urlpatterns = [
    path("dashboard/", views.admin_dashboard, name="dashboard"),
    path("users/<int:user_id>/toggle-active/", views.toggle_user_active, name="toggle_user_active"),
    path("users/<int:user_id>/role/", views.update_user_role, name="update_user_role"),
]