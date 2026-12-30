from allauth.account.signals import user_signed_up
from django.contrib import messages
from django.dispatch import receiver

from .services import send_email_otp


@receiver(user_signed_up)
def on_user_signed_up(request, user, **kwargs):
    target_email = (user.email or "").strip().lower()
    if not target_email:
        return

    if request is not None:
        request.session["otp_pending_user_id"] = user.pk
        request.session["otp_verified"] = False

    try:
        send_email_otp(user=user, email=target_email, request=request)
    except Exception as exc:
        if request is not None:
            messages.warning(
                request,
                f"Account created, but sending the OTP email failed ({exc}). Click Resend OTP to try again.",
            )