from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("settings/", views.profile_settings, name="profile_settings"),
    path("verify-phone/", views.phone_verify, name="phone_verify"),
]