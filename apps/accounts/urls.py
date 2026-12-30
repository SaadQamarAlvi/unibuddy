from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("profile/", views.profile_settings, name="profile_settings"),
    path("otp/verify/", views.email_otp_verify, name="email_otp_verify"),
    path("otp/resend/", views.email_otp_resend, name="email_otp_resend"),
]