from django.conf import settings
from django.shortcuts import redirect
from django.urls import NoReverseMatch, reverse

from .models import EmailOTP


class OtpRequiredMiddleware:
    """Redirect users with a pending Email OTP to the verification screen."""

    EXEMPT_PREFIXES = (
        "/admin/",
        "/static/",
        "/media/",
        "/accounts/logout/",
        "/accounts/google/",
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(settings, "EMAIL_OTP_ENABLED", True) and request.user.is_authenticated:
            path = request.path
            exempt_paths = self._get_exempt_paths()

            if path in exempt_paths or path.startswith(self.EXEMPT_PREFIXES):
                return self.get_response(request)

            pending_user_id = request.session.get("otp_pending_user_id")
            is_verified = request.session.get("otp_verified", False)

            has_active_otp = (
                pending_user_id == request.user.pk and not is_verified
            ) or EmailOTP.objects.filter(user=request.user, is_used=False).exists()

            if has_active_otp:
                request.session["otp_pending_user_id"] = request.user.pk
                request.session["otp_verified"] = False
                return redirect("accounts:email_otp_verify")

        return self.get_response(request)

    @staticmethod
    def _get_exempt_paths():
        paths = set()
        for name in ("accounts:email_otp_verify", "accounts:email_otp_resend"):
            try:
                paths.add(reverse(name))
            except NoReverseMatch:
                pass
        return paths