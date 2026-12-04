from django.urls import path

from . import views

app_name = "lost_found"

urlpatterns = [
    path("", views.lost_found_list, name="list"),
    path("new/", views.lost_found_create, name="create"),
    path("<int:pk>/", views.lost_found_detail, name="detail"),
    path("<int:pk>/toggle-resolved/", views.lost_found_toggle_resolved, name="toggle_resolved"),
]