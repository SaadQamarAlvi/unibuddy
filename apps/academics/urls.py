from django.urls import path

from . import views

app_name = "academics"

urlpatterns = [
    path("study-materials/", views.study_materials_list, name="study_list"),
    path("study-materials/new/", views.study_material_create, name="study_create"),
    path("entry-test-papers/", views.entry_test_list, name="entry_test_list"),
    path("entry-test-papers/new/", views.entry_test_create, name="entry_test_create"),
    path("resources/<int:pk>/", views.resource_detail, name="detail"),
    path("resources/<int:pk>/archive/", views.resource_archive, name="archive"),
]