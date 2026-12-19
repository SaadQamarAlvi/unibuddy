from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("profile/", include("apps.accounts.urls", namespace="accounts")),
    path("lost-found/", include("apps.lost_found.urls", namespace="lost_found")),
    path("", include("apps.academics.urls", namespace="academics")),
    path("events/", include("apps.events.urls", namespace="events")),
    path("opportunities/", include("apps.opportunities.urls", namespace="opportunities")),
    path("notifications/", include("apps.notifications.urls", namespace="notifications")),
    path("moderation/", include("apps.moderation.urls", namespace="moderation")),
    path("", include("apps.core.urls", namespace="core")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)