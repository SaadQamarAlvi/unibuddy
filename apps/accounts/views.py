from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import PhoneOTPRequestForm, PhoneOTPVerifyForm, StudentProfileForm
from .models import PhoneOTP


def _demo_otp_enabled() -> bool:
    return getattr(settings, "OTP_DEMO_MODE", settings.DEBUG)


@login_required
def profile_settings(request):
    original_phone = request.user.phone_number
    if request.method == "POST":
        form = StudentProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            user = form.save(commit=False)
            if user.phone_number != original_phone:
                user.is_phone_verified = False
                user.phone_verified_at = None
            user.save()
            messages.success(request, "Your UniBuddy profile has been updated.")
            return redirect("core:dashboard")
    else:
        form = StudentProfileForm(instance=request.user)

    return render(
        request,
        "accounts/profile_settings.html",
        {
            "form": form,
            "page_title": "Profile & Campus Settings",
        },
    )


@login_required
def phone_verify(request):
    user = request.user
    latest_otp = PhoneOTP.objects.filter(user=user).first()
    demo_code = request.session.get("demo_phone_otp") if _demo_otp_enabled() else None

    request_form = PhoneOTPRequestForm(initial={"phone_number": user.phone_number})
    verify_form = PhoneOTPVerifyForm()

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "send":
            request_form = PhoneOTPRequestForm(request.POST)
            if request_form.is_valid():
                phone = request_form.cleaned_data["phone_number"]
                now = timezone.now()
                cooldown_cutoff = now - timedelta(seconds=PhoneOTP.RESEND_COOLDOWN_SECONDS)
                if latest_otp and latest_otp.created_at > cooldown_cutoff:
                    wait_sec = int((latest_otp.created_at + timedelta(seconds=PhoneOTP.RESEND_COOLDOWN_SECONDS) - now).total_seconds()) + 1
                    messages.warning(request, f"Please wait {wait_sec}s before requesting another OTP.")
                else:
                    otp_obj, code = PhoneOTP.issue_for_user(user, phone)
                    user.phone_number = phone
                    user.is_phone_verified = False
                    user.phone_verified_at = None
                    user.save(update_fields=["phone_number", "is_phone_verified", "phone_verified_at"])

                    if _demo_otp_enabled():
                        request.session["demo_phone_otp"] = code
                        request.session["demo_phone_otp_phone"] = phone
                        demo_code = code
                        messages.info(
                            request,
                            f"Sandbox/Demo OTP generated for {phone} (expires in {PhoneOTP.TTL_MINUTES} min).",
                        )
                    else:
                        # Plug in your SMS gateway provider call here for production.
                        messages.info(request, f"Verification code sent to {phone}.")
                    latest_otp = otp_obj
                    return redirect("accounts:phone_verify")

        elif action == "verify":
            verify_form = PhoneOTPVerifyForm(request.POST)
            if verify_form.is_valid():
                code = verify_form.cleaned_data["code"]
                active_otp = PhoneOTP.objects.filter(user=user, is_used=False).first()
                if not active_otp:
                    messages.error(request, "No active OTP found. Please request a new code.")
                elif active_otp.is_expired:
                    messages.error(request, "This OTP has expired. Please request a new code.")
                elif active_otp.attempts >= PhoneOTP.MAX_ATTEMPTS:
                    messages.error(request, "Too many incorrect attempts. Request a new OTP.")
                elif active_otp.verify_code(code):
                    user.phone_number = active_otp.phone_number
                    user.is_phone_verified = True
                    user.phone_verified_at = timezone.now()
                    user.save(update_fields=["phone_number", "is_phone_verified", "phone_verified_at"])
                    request.session.pop("demo_phone_otp", None)
                    request.session.pop("demo_phone_otp_phone", None)
                    messages.success(request, "Mobile number verified successfully.")
                    return redirect("accounts:profile_settings")
                else:
                    remaining = max(0, PhoneOTP.MAX_ATTEMPTS - active_otp.attempts)
                    messages.error(request, f"Invalid OTP. {remaining} attempt(s) remaining.")

    return render(
        request,
        "accounts/phone_verify.html",
        {
            "page_title": "Verify Mobile Number",
            "request_form": request_form,
            "verify_form": verify_form,
            "latest_otp": latest_otp,
            "demo_mode": _demo_otp_enabled(),
            "demo_code": demo_code,
            "demo_phone": request.session.get("demo_phone_otp_phone"),
        },
    )