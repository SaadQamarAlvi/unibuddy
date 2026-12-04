from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .forms import StudentProfileForm


@login_required
def profile_settings(request):
    if request.method == "POST":
        form = StudentProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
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
