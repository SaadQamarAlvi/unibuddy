from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .models import EmailOTP, User
from .services import send_email_otp


class ProfileSettingsForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["full_name", "university", "department", "org_name"]


@login_required
def profile_settings(request):
    if request.method == "POST":
        form = ProfileSettingsForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile & campus settings updated.")
            return redirect("accounts:profile_settings")
    else:
        form = ProfileSettingsForm(instance=request.user)

    return render(
        request,
        "accounts/profile_settings.html",
        {
            "page_title": "Profile & Settings",
            "form": form,
        },
    )


@login_required
def email_otp_verify(request):
    pending_user_id = request.session.get("otp_pending_user_id")
    if pending_user_id != request.user.pk or request.session.get("otp_verified", True):
        return redirect("core:dashboard")

    latest_otp = EmailOTP.objects.filter(user=request.user, is_used=False).first()
    target_email = (latest_otp.email if latest_otp else request.user.email or "").strip()

    if request.method == "POST":
        code = (request.POST.get("code") or "").strip()

        if not latest_otp:
            messages.error(request, "No active verification code found. Request a new OTP.")
        elif latest_otp.is_expired:
            messages.error(request, "That code has expired. Click Resend OTP for a new one.")
        elif latest_otp.attempts >= EmailOTP.MAX_ATTEMPTS:
            messages.error(request, "Too many incorrect attempts. Click Resend OTP.")
        elif latest_otp.verify_code(code):
            request.session["otp_verified"] = True
            request.session.pop("otp_pending_user_id", None)
            messages.success(request, "Email verified! Welcome to UniBuddy.")
            return redirect("core:dashboard")
        else:
            remaining = max(0, EmailOTP.MAX_ATTEMPTS - latest_otp.attempts)
            messages.error(
                request,
                f"Invalid OTP code. {remaining} attempt(s) remaining.",
            )

    return render(
        request,
        "accounts/otp_verify.html",
        {
            "page_title": "Verify Email OTP",
            "target_email": target_email,
            "latest_otp": latest_otp,
            "ttl_minutes": EmailOTP.TTL_MINUTES,
        },
    )


@login_required
@require_POST
def email_otp_resend(request):
    latest_otp = EmailOTP.objects.filter(user=request.user, is_used=False).first()
    if latest_otp and not latest_otp.can_resend():
        messages.warning(
            request,
            f"Please wait {EmailOTP.RESEND_COOLDOWN_SECONDS} seconds before requesting another OTP.",
        )
        return redirect("accounts:email_otp_verify")

    target_email = (latest_otp.email if latest_otp else request.user.email or "").strip()
    try:
        send_email_otp(user=request.user, email=target_email, request=request)
        messages.success(request, f"A new 6-digit OTP was sent to {target_email}.")
    except Exception as exc:
        messages.error(request, f"Could not send email OTP: {exc}")

    return redirect("accounts:email_otp_verify")