from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.models import University
from .forms import OpportunityForm
from .models import Opportunity


def _default_university(user):
    if getattr(user, "university", None):
        return user.university
    return University.objects.filter(is_active=True).first() or University.objects.first()


@login_required
def opportunity_list(request):
    qs = (
        Opportunity.objects.select_related("author", "university", "department")
        .filter(status=Opportunity.Status.OPEN)
        .order_by("-created_at")
    )
    opp_type = request.GET.get("type", "").strip().upper()
    mode = request.GET.get("mode", "").strip().upper()
    q = request.GET.get("q", "").strip()
    if opp_type in Opportunity.OpportunityType.values:
        qs = qs.filter(opportunity_type=opp_type)
    if mode in Opportunity.WorkMode.values:
        qs = qs.filter(work_mode=mode)
    if q:
        qs = qs.filter(
            Q(title__icontains=q)
            | Q(organization_name__icontains=q)
            | Q(location_text__icontains=q)
            | Q(description__icontains=q)
        )
    return render(
        request,
        "opportunities/opportunity_list.html",
        {
            "page_title": "Internships & Jobs",
            "opportunities": qs,
            "type_choices": Opportunity.OpportunityType.choices,
            "mode_choices": Opportunity.WorkMode.choices,
            "selected_type": opp_type,
            "selected_mode": mode,
            "search_query": q,
        },
    )


@login_required
def opportunity_create(request):
    uni = _default_university(request.user)
    if uni is None:
        messages.error(request, "Configure a university in Campus Settings first.")
        return redirect("accounts:profile_settings")

    if request.method == "POST":
        form = OpportunityForm(request.POST, user=request.user)
        if form.is_valid():
            opp = form.save(commit=False)
            opp.author = request.user
            opp.university = uni
            opp.save()
            messages.success(request, "Opportunity posted.")
            return redirect("opportunities:detail", pk=opp.pk)
    else:
        form = OpportunityForm(user=request.user)

    return render(
        request,
        "opportunities/opportunity_form.html",
        {"page_title": "Post Internship or Job", "form": form},
    )


@login_required
def opportunity_detail(request, pk):
    opp = get_object_or_404(
        Opportunity.objects.select_related("author", "university", "department"),
        pk=pk,
    )
    can_manage = request.user == opp.author or request.user.is_staff
    return render(
        request,
        "opportunities/opportunity_detail.html",
        {"page_title": opp.title, "opportunity": opp, "can_manage": can_manage},
    )


@login_required
def opportunity_toggle_status(request, pk):
    if request.method != "POST":
        return HttpResponseForbidden("Method not allowed.")
    opp = get_object_or_404(Opportunity, pk=pk)
    if request.user != opp.author and not request.user.is_staff:
        return HttpResponseForbidden("Permission denied.")
    opp.status = (
        Opportunity.Status.CLOSED
        if opp.status == Opportunity.Status.OPEN
        else Opportunity.Status.OPEN
    )
    opp.save(update_fields=["status", "updated_at"])
    messages.success(request, f"Opportunity marked as {opp.get_status_display()}.")
    return redirect("opportunities:detail", pk=opp.pk)