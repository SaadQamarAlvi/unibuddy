from django.conf import settings
from django.core.mail import send_mail

from .models import EmailOTP


def send_email_otp(user, email: str | None = None, request=None) -> EmailOTP:
    target_email = (email or user.email or "").strip().lower()
    if not target_email:
        raise ValueError("Cannot send Email OTP: user has no email address.")

    otp, code = EmailOTP.issue_for_user(user=user, email=target_email)

    subject = "UniBuddy — Your Email Verification Code"
    message = (
        f"Hi {user.get_display_name()},\n\n"
        f"Your UniBuddy verification code is: {code}\n\n"
        f"This code expires in {EmailOTP.TTL_MINUTES} minutes. "
        f"If you did not request this, you can ignore this email.\n"
    )
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", settings.EMAIL_HOST_USER)

    send_mail(
        subject=subject,
        message=message,
        from_email=from_email,
        recipient_list=[target_email],
        fail_silently=False,
    )

    if request is not None:
        request.session["otp_pending_user_id"] = user.pk
        request.session["otp_verified"] = False

    return otp