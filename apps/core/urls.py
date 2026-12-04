from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.welcome, name="welcome"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path(
        "sections/<slug:section_slug>/",
        views.section_placeholder,
        name="section_placeholder",
    ),
]
