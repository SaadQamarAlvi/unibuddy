from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("settings/", views.profile_settings, name="profile_settings"),
]
