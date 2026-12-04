from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .forms import NotificationPreferenceForm
from .models import Notification, NotificationPreference


@login_required
def notifications_center(request):
    prefs, _ = NotificationPreference.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = NotificationPreferenceForm(request.POST, instance=prefs)
        if form.is_valid():
            form.save()
            messages.success(request, "Notification preferences saved.")
            return redirect("notifications:center")
    else:
        form = NotificationPreferenceForm(instance=prefs)

    items = Notification.objects.filter(recipient=request.user)[:30]
    unread_count = Notification.objects.filter(recipient=request.user, is_read=False).count()
    return render(
        request,
        "notifications/center.html",
        {
            "page_title": "Notifications & Preferences",
            "notifications": items,
            "unread_count": unread_count,
            "form": form,
        },
    )


@login_required
def mark_notification_read(request, pk):
    if request.method != "POST":
        return HttpResponseForbidden("Method not allowed.")
    notif = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notif.is_read = True
    notif.save(update_fields=["is_read"])
    if notif.target_url:
        return redirect(notif.target_url)
    return redirect("notifications:center")


@login_required
def mark_all_read(request):
    if request.method != "POST":
        return HttpResponseForbidden("Method not allowed.")
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    messages.success(request, "All notifications marked as read.")
    return redirect("notifications:center")