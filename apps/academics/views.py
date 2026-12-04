from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.models import Category, University
from .forms import StudyResourceForm
from .models import StudyResource


def _resolve_default_university(user):
    if getattr(user, "university", None):
        return user.university
    return University.objects.filter(is_active=True).first() or University.objects.first()


def _resource_queryset_for_scope(scope):
    return (
        StudyResource.objects.select_related("author", "university", "department", "category")
        .filter(scope=scope, status=StudyResource.Status.ACTIVE)
        .order_by("-created_at")
    )


def _filtered_resources(request, scope):
    qs = _resource_queryset_for_scope(scope)
    resource_type = request.GET.get("type", "").strip().upper()
    semester = request.GET.get("semester", "").strip()
    year = request.GET.get("year", "").strip()
    category_slug = request.GET.get("category", "").strip()
    query = request.GET.get("q", "").strip()

    if resource_type in StudyResource.ResourceType.values:
        qs = qs.filter(resource_type=resource_type)
    if semester.isdigit():
        qs = qs.filter(semester=int(semester))
    if year.isdigit():
        qs = qs.filter(resource_year=int(year))
    if category_slug:
        qs = qs.filter(category__slug=category_slug)
    if query:
        qs = qs.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(subject_name__icontains=query)
            | Q(degree_program__icontains=query)
            | Q(test_name__icontains=query)
            | Q(target_university_name__icontains=query)
            | Q(program_name__icontains=query)
        )

    categories = Category.objects.filter(is_active=True)
    return qs, {
        "resources": qs,
        "categories": categories,
        "resource_types": StudyResource.ResourceType.choices,
        "selected_type": resource_type,
        "selected_semester": semester,
        "selected_year": year,
        "selected_category": category_slug,
        "search_query": query,
    }


@login_required
def study_materials_list(request):
    _, ctx = _filtered_resources(request, StudyResource.Scope.COURSE_STUDY)
    ctx.update(
        {
            "page_title": "Study Materials & Past Papers",
            "section_heading": "Study Materials & Past Papers",
            "section_subtitle": "Course notes, slides, study guides, and past papers shared by students.",
            "current_scope": StudyResource.Scope.COURSE_STUDY,
            "create_url_name": "academics:study_create",
        }
    )
    return render(request, "academics/resource_list.html", ctx)


@login_required
def entry_test_list(request):
    _, ctx = _filtered_resources(request, StudyResource.Scope.ENTRY_TEST)
    ctx.update(
        {
            "page_title": "Entry Test Papers",
            "section_heading": "Entry Test Papers",
            "section_subtitle": "Sample papers, practice sets, and entry test prep resources.",
            "current_scope": StudyResource.Scope.ENTRY_TEST,
            "create_url_name": "academics:entry_test_create",
        }
    )
    return render(request, "academics/resource_list.html", ctx)


def _create_resource_view(request, fixed_scope, page_title, success_redirect_name):
    default_uni = _resolve_default_university(request.user)
    if default_uni is None:
        messages.error(
            request, "Please configure a university in Campus Settings or Admin first."
        )
        return redirect("accounts:profile_settings")

    if request.method == "POST":
        form = StudyResourceForm(
            request.POST, request.FILES, user=request.user, fixed_scope=fixed_scope
        )
        if form.is_valid():
            resource = form.save(commit=False)
            resource.author = request.user
            resource.university = default_uni
            resource.scope = fixed_scope
            if not resource.department and getattr(request.user, "department", None):
                if request.user.department.university_id == default_uni.id:
                    resource.department = request.user.department
            resource.save()
            messages.success(request, "Your academic resource has been published.")
            return redirect("academics:detail", pk=resource.pk)
    else:
        initial = {}
        if getattr(request.user, "department", None):
            if request.user.department.university_id == default_uni.id:
                initial["department"] = request.user.department
        form = StudyResourceForm(
            user=request.user, fixed_scope=fixed_scope, initial=initial
        )

    return render(
        request,
        "academics/resource_form.html",
        {
            "page_title": page_title,
            "form": form,
            "fixed_scope": fixed_scope,
            "cancel_url_name": success_redirect_name,
        },
    )


@login_required
def study_material_create(request):
    return _create_resource_view(
        request,
        fixed_scope=StudyResource.Scope.COURSE_STUDY,
        page_title="Upload Study Material / Past Paper",
        success_redirect_name="academics:study_list",
    )


@login_required
def entry_test_create(request):
    return _create_resource_view(
        request,
        fixed_scope=StudyResource.Scope.ENTRY_TEST,
        page_title="Upload Entry Test Resource",
        success_redirect_name="academics:entry_test_list",
    )


@login_required
def resource_detail(request, pk):
    resource = get_object_or_404(
        StudyResource.objects.select_related("author", "university", "department", "category"),
        pk=pk,
    )
    can_manage = request.user == resource.author or request.user.is_staff
    if resource.status != StudyResource.Status.ACTIVE and not can_manage:
        return HttpResponseForbidden("This resource is not publicly available.")

    back_url_name = (
        "academics:entry_test_list"
        if resource.scope == StudyResource.Scope.ENTRY_TEST
        else "academics:study_list"
    )
    return render(
        request,
        "academics/resource_detail.html",
        {
            "page_title": resource.title,
            "resource": resource,
            "can_manage": can_manage,
            "back_url_name": back_url_name,
        },
    )


@login_required
def resource_archive(request, pk):
    if request.method != "POST":
        return HttpResponseForbidden("Method not allowed.")

    resource = get_object_or_404(StudyResource, pk=pk)
    if request.user != resource.author and not request.user.is_staff:
        return HttpResponseForbidden("You do not have permission to modify this resource.")

    if resource.status == StudyResource.Status.ARCHIVED:
        resource.status = StudyResource.Status.ACTIVE
        resource.save(update_fields=["status", "updated_at"])
        messages.info(request, "Resource restored to Active.")
    else:
        resource.status = StudyResource.Status.ARCHIVED
        resource.save(update_fields=["status", "updated_at"])
        messages.success(request, "Resource archived.")

    return redirect("academics:detail", pk=resource.pk)