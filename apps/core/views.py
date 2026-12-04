from django.db.models import Q
from django.shortcuts import redirect, render
from django.urls import reverse

from apps.academics.models import StudyResource
from apps.events.models import CampusEvent
from apps.lost_found.models import LostItem
from apps.opportunities.models import Opportunity


def _dashboard_context(request):
    query = request.GET.get("q", "").strip()
    needs_campus_setup = (
        request.user.is_authenticated and request.user.university is None
    )
    recent_lost_found = (
        LostItem.objects.select_related("author", "university")
        .filter(status=LostItem.Status.ACTIVE)
        .order_by("-created_at")[:5]
    )
    recent_resources = (
        StudyResource.objects.select_related("author", "university")
        .filter(status=StudyResource.Status.ACTIVE)
        .order_by("-created_at")[:5]
    )

    search_results = []
    if query:
        for item in LostItem.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(location_text__icontains=query),
            status=LostItem.Status.ACTIVE,
        )[:5]:
            search_results.append({
                "section": "Lost & Found",
                "title": item.title,
                "url": reverse("lost_found:detail", args=[item.pk]),
            })

        for res in StudyResource.objects.filter(
            Q(title__icontains=query) | Q(subject_name__icontains=query) | Q(test_name__icontains=query),
            status=StudyResource.Status.ACTIVE,
        )[:5]:
            search_results.append({
                "section": "Academics",
                "title": res.title,
                "url": reverse("academics:detail", args=[res.pk]),
            })

        for ev in CampusEvent.objects.filter(
            Q(title__icontains=query) | Q(summary__icontains=query) | Q(venue__icontains=query),
            status=CampusEvent.Status.ACTIVE,
        )[:5]:
            search_results.append({
                "section": "Events & News",
                "title": ev.title,
                "url": reverse("events:detail", args=[ev.pk]),
            })

        for opp in Opportunity.objects.filter(
            Q(title__icontains=query) | Q(organization_name__icontains=query) | Q(description__icontains=query),
            status=Opportunity.Status.OPEN,
        )[:5]:
            search_results.append({
                "section": "Internships & Jobs",
                "title": opp.title,
                "url": reverse("opportunities:detail", args=[opp.pk]),
            })

    return {
        "page_title": "UniBuddy — Campus Hub",
        "search_query": query,
        "search_results": search_results,
        "needs_campus_setup": needs_campus_setup,
        "recent_updates": [],
        "recent_lost_found": recent_lost_found,
        "recent_resources": recent_resources,
    }


def welcome(request):
    return render(request, "core/dashboard.html", _dashboard_context(request))


def dashboard(request):
    return render(request, "core/dashboard.html", _dashboard_context(request))


def section_placeholder(request, section_slug):
    if not request.user.is_authenticated:
        login_url = reverse("account_login")
        return redirect(f"{login_url}?next={request.get_full_path()}")

    direct_routes = {
        "lost-found": "lost_found:list",
        "study-materials": "academics:study_list",
        "entry-test-papers": "academics:entry_test_list",
        "events-news": "events:list",
        "internships-jobs": "opportunities:list",
        "notifications": "notifications:center",
    }
    if section_slug in direct_routes:
        return redirect(direct_routes[section_slug])

    return render(
        request,
        "core/section_placeholder.html",
        {
            "page_title": "UniBuddy Section",
            "section_title": "UniBuddy Section",
            "target_phase": "Upcoming",
        },
    )