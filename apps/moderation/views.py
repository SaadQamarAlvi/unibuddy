from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

User = get_user_model()


def _is_staff_or_moderator(user) -> bool:
    if not user.is_authenticated:
        return False
    role = getattr(user, "role", "")
    return bool(user.is_superuser or user.is_staff or role in {"ADMIN", "MODERATOR"})


def _safe_content_counts():
    counts = {}
    app_models = [
        ("lost_found", "LostFoundPost", "Lost & Found"),
        ("academics", "StudyResource", "Study Resources"),
        ("events", "Event", "Events"),
        ("opportunities", "Opportunity", "Opportunities"),
    ]
    for app_label, model_name, label in app_models:
        try:
            module = __import__(f"apps.{app_label}.models", fromlist=[model_name])
            model = getattr(module, model_name)
            counts[label] = model.objects.count()
        except Exception:
            counts[label] = None
    return counts


@login_required
def admin_dashboard(request):
    if not _is_staff_or_moderator(request.user):
        return HttpResponseForbidden("Staff, admin, or moderator access required.")

    query = (request.GET.get("q") or "").strip()
    role_filter = (request.GET.get("role") or "").strip().upper()

    users_qs = User.objects.order_by("-date_joined")
    if query:
        users_qs = users_qs.filter(Q(email__icontains=query) | Q(full_name__icontains=query))
    if role_filter and hasattr(User, "Role") and role_filter in User.Role.values:
        users_qs = users_qs.filter(role=role_filter)

    try:
        from allauth.account.models import EmailAddress

        verified_emails_count = EmailAddress.objects.filter(verified=True).values("user_id").distinct().count()
    except Exception:
        verified_emails_count = None

    phone_verified_count = (
        User.objects.filter(is_phone_verified=True).count()
        if hasattr(User, "is_phone_verified")
        else 0
    )

    stats = {
        "total_users": User.objects.count(),
        "active_users": User.objects.filter(is_active=True).count(),
        "staff_users": User.objects.filter(Q(is_staff=True) | Q(is_superuser=True)).count(),
        "verified_emails": verified_emails_count,
        "verified_phones": phone_verified_count,
    }

    role_choices = User.Role.choices if hasattr(User, "Role") else []

    return render(
        request,
        "moderation/dashboard.html",
        {
            "page_title": "Custom Admin Dashboard",
            "stats": stats,
            "content_counts": _safe_content_counts(),
            "users": users_qs[:50],
            "query": query,
            "role_filter": role_filter,
            "role_choices": role_choices,
        },
    )


@login_required
def toggle_user_active(request, user_id):
    if request.method != "POST":
        return HttpResponseForbidden("Method not allowed.")
    if not _is_staff_or_moderator(request.user):
        return HttpResponseForbidden("Staff, admin, or moderator access required.")

    target = get_object_or_404(User, pk=user_id)
    if target.pk == request.user.pk:
        messages.warning(request, "You cannot suspend your own account.")
        return redirect("moderation:dashboard")

    target.is_active = not target.is_active
    target.save(update_fields=["is_active"])
    status_label = "activated" if target.is_active else "suspended"
    messages.success(request, f"Account {target.email} has been {status_label}.")
    return redirect("moderation:dashboard")


@login_required
def update_user_role(request, user_id):
    if request.method != "POST":
        return HttpResponseForbidden("Method not allowed.")
    if not (request.user.is_superuser or request.user.is_staff):
        return HttpResponseForbidden("Only staff/superusers can change roles.")

    target = get_object_or_404(User, pk=user_id)
    new_role = (request.POST.get("role") or "").strip().upper()
    if hasattr(User, "Role") and new_role in User.Role.values:
        target.role = new_role
        target.save(update_fields=["role"])
        messages.success(request, f"Updated role for {target.email} to {new_role}.")
    else:
        messages.error(request, "Invalid role selection.")
    return redirect("moderation:dashboard")