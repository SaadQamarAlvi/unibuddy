from django.conf import settings


def unibuddy_globals(request):
    """Provides shared dashboard navigation data and feature flags."""
    sections = [
        {
            "key": "lost_found",
            "title": "Lost & Found",
            "subtitle": "Report or find lost items on campus safely.",
            "badge": "Campus Safety",
            "url_name": "core:section_placeholder",
            "url_slug": "lost-found",
            "phase": "Phase 3",
        },
        {
            "key": "study_materials",
            "title": "Study Materials & Past Papers",
            "subtitle": "Notes, slides, guides & past papers by semester.",
            "badge": "Academics",
            "url_name": "core:section_placeholder",
            "url_slug": "study-materials",
            "phase": "Phase 4",
        },
        {
            "key": "events_news",
            "title": "University Events & News",
            "subtitle": "Seminars, society meetups & verified notices.",
            "badge": "Campus Buzz",
            "url_name": "core:section_placeholder",
            "url_slug": "events-news",
            "phase": "Phase 5",
        },
        {
            "key": "internships_jobs",
            "title": "Internships & Jobs",
            "subtitle": "Internships, part-time roles & grad openings.",
            "badge": "Careers",
            "url_name": "core:section_placeholder",
            "url_slug": "internships-jobs",
            "phase": "Phase 5",
        },
        {
            "key": "notifications",
            "title": "Notifications",
            "subtitle": "In-app alerts, topic subscriptions & email digests.",
            "badge": "Alerts",
            "url_name": "core:section_placeholder",
            "url_slug": "notifications",
            "phase": "Phase 6",
        },
        {
            "key": "entry_test_papers",
            "title": "Entry Test Papers",
            "subtitle": "Prep resources, practice sets & test guides.",
            "badge": "Admissions",
            "url_name": "core:section_placeholder",
            "url_slug": "entry-test-papers",
            "phase": "Phase 4",
        },
    ]

    unread_notifications_count = 0
    if request.user.is_authenticated:
        unread_notifications_count = 0

    return {
        "unibuddy_sections": sections,
        "unread_notifications_count": unread_notifications_count,
        "google_oauth_configured": bool(
            getattr(settings, "GOOGLE_CLIENT_ID", "").strip()
            and not getattr(settings, "GOOGLE_CLIENT_ID", "").startswith("your-google-client-id")
        ),
    }
