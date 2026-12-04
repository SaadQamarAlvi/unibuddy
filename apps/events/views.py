from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.models import University
from .forms import CampusEventForm
from .models import CampusEvent


def _default_university(user):
    if getattr(user, "university", None):
        return user.university
    return University.objects.filter(is_active=True).first() or University.objects.first()


@login_required
def event_list(request):
    qs = (
        CampusEvent.objects.select_related("author", "university", "department", "category")
        .filter(status=CampusEvent.Status.ACTIVE)
        .order_by("-created_at")
    )
    kind = request.GET.get("kind", "").strip().upper()
    q = request.GET.get("q", "").strip()
    if kind in CampusEvent.Kind.values:
        qs = qs.filter(kind=kind)
    if q:
        qs = qs.filter(
            Q(title__icontains=q) | Q(summary__icontains=q) | Q(venue__icontains=q)
        )
    return render(
        request,
        "events/event_list.html",
        {
            "page_title": "University Events & News",
            "events": qs,
            "kind_choices": CampusEvent.Kind.choices,
            "selected_kind": kind,
            "search_query": q,
        },
    )


@login_required
def event_create(request):
    uni = _default_university(request.user)
    if uni is None:
        messages.error(request, "Configure a university in Campus Settings first.")
        return redirect("accounts:profile_settings")

    if request.method == "POST":
        form = CampusEventForm(request.POST, user=request.user)
        if form.is_valid():
            ev = form.save(commit=False)
            ev.author = request.user
            ev.university = uni
            ev.save()
            messages.success(request, "Event / notice published.")
            return redirect("events:detail", pk=ev.pk)
    else:
        form = CampusEventForm(user=request.user)

    return render(
        request,
        "events/event_form.html",
        {"page_title": "Post Event or Campus News", "form": form},
    )


@login_required
def event_detail(request, pk):
    ev = get_object_or_404(
        CampusEvent.objects.select_related("author", "university", "department", "category"),
        pk=pk,
    )
    can_manage = request.user == ev.author or request.user.is_staff
    return render(
        request,
        "events/event_detail.html",
        {"page_title": ev.title, "event": ev, "can_manage": can_manage},
    )


@login_required
def event_toggle_archive(request, pk):
    if request.method != "POST":
        return HttpResponseForbidden("Method not allowed.")
    ev = get_object_or_404(CampusEvent, pk=pk)
    if request.user != ev.author and not request.user.is_staff:
        return HttpResponseForbidden("Permission denied.")
    ev.status = (
        CampusEvent.Status.ACTIVE
        if ev.status == CampusEvent.Status.ARCHIVED
        else CampusEvent.Status.ARCHIVED
    )
    ev.save(update_fields=["status", "updated_at"])
    messages.success(request, f"Marked as {ev.get_status_display()}.")
    return redirect("events:detail", pk=ev.pk)