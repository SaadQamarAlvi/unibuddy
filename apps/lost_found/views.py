from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.models import Category, Department, University
from .models import LostItem, LostItemClaim


class LostItemForm(forms.ModelForm):
    class Meta:
        model = LostItem
        fields = [
            "item_type",
            "title",
            "category",
            "department",
            "location_text",
            "event_date",
            "description",
            "image",
        ]
        widgets = {
            "item_type": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Black Lenovo Laptop Charger or Student ID Card",
                }
            ),
            "category": forms.Select(attrs={"class": "form-select"}),
            "department": forms.Select(attrs={"class": "form-select"}),
            "location_text": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Central Library 2nd Floor or CS Block Room 104",
                }
            ),
            "event_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Add helpful details without sharing private phone or CNIC numbers.",
                }
            ),
            "image": forms.ClearableFileInput(
                attrs={"class": "form-control", "accept": "image/*"}
            ),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = Category.objects.filter(
            section=Category.Section.LOST_FOUND,
            is_active=True,
        )
        self.fields["category"].required = False
        if user and getattr(user, "university_id", None):
            self.fields["department"].queryset = Department.objects.filter(
                university_id=user.university_id
            )
        else:
            self.fields["department"].queryset = Department.objects.all()
        self.fields["department"].required = False


class LostItemClaimForm(forms.ModelForm):
    class Meta:
        model = LostItemClaim
        fields = ["message"]
        widgets = {
            "message": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Share identifying details or a safe campus meetup spot...",
                }
            ),
        }
        labels = {"message": "Send a safe in-app note to the poster"}


def _resolve_default_university(user):
    if getattr(user, "university", None):
        return user.university
    return University.objects.filter(is_active=True).first() or University.objects.first()


@login_required
def lost_found_list(request):
    item_type = request.GET.get("type", "").strip().upper()
    status_filter = request.GET.get("status", "ACTIVE").strip().upper()
    category_slug = request.GET.get("category", "").strip()
    query = request.GET.get("q", "").strip()

    items = LostItem.objects.select_related(
        "author", "university", "department", "category"
    ).exclude(status=LostItem.Status.ARCHIVED)

    if item_type in (LostItem.ItemType.LOST, LostItem.ItemType.FOUND):
        items = items.filter(item_type=item_type)
    if status_filter in (LostItem.Status.ACTIVE, LostItem.Status.RESOLVED):
        items = items.filter(status=status_filter)
    if category_slug:
        items = items.filter(category__slug=category_slug)
    if query:
        items = items.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(location_text__icontains=query)
        )

    categories = Category.objects.filter(
        section=Category.Section.LOST_FOUND, is_active=True
    )

    return render(
        request,
        "lost_found/item_list.html",
        {
            "page_title": "Lost & Found",
            "items": items,
            "categories": categories,
            "selected_type": item_type,
            "selected_status": status_filter,
            "selected_category": category_slug,
            "search_query": query,
        },
    )


@login_required
def lost_found_create(request):
    default_uni = _resolve_default_university(request.user)
    if default_uni is None:
        messages.error(
            request, "Please add a university in Campus Settings or Admin first."
        )
        return redirect("accounts:profile_settings")

    if request.method == "POST":
        form = LostItemForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            item = form.save(commit=False)
            item.author = request.user
            item.university = default_uni
            if not item.department and getattr(request.user, "department", None):
                if request.user.department.university_id == default_uni.id:
                    item.department = request.user.department
            item.save()
            messages.success(
                request,
                f"Your {item.get_item_type_display().lower()} post has been published.",
            )
            return redirect("lost_found:detail", pk=item.pk)
    else:
        initial = {}
        if getattr(request.user, "department", None):
            if request.user.department.university_id == default_uni.id:
                initial["department"] = request.user.department
        form = LostItemForm(user=request.user, initial=initial)

    return render(
        request,
        "lost_found/item_form.html",
        {"page_title": "Report Lost or Found Item", "form": form, "is_edit": False},
    )


@login_required
def lost_found_detail(request, pk):
    item = get_object_or_404(
        LostItem.objects.select_related("author", "university", "department", "category"),
        pk=pk,
    )
    can_manage = request.user == item.author or request.user.is_staff
    all_claims = list(
        item.claims.select_related("sender", "recipient", "parent_claim").order_by("created_at")
    )

    if can_manage:
        claims = all_claims
    else:
        my_claim_ids = {c.pk for c in all_claims if c.sender_id == request.user.pk}
        claims = [
            c
            for c in all_claims
            if c.sender_id == request.user.pk
            or c.recipient_id == request.user.pk
            or (c.parent_claim_id in my_claim_ids)
        ]

    reply_to_id = request.GET.get("reply_to") or request.POST.get("reply_to_claim_id")
    reply_to_claim = None
    if reply_to_id:
        reply_to_claim = next(
            (c for c in all_claims if str(c.pk) == str(reply_to_id)), None
        )

    if request.method == "POST":
        claim_form = LostItemClaimForm(request.POST)
        if claim_form.is_valid():
            claim = claim_form.save(commit=False)
            claim.item = item
            claim.sender = request.user
            if reply_to_claim and reply_to_claim.sender_id != request.user.pk:
                claim.parent_claim = reply_to_claim
                claim.recipient = reply_to_claim.sender
            elif not can_manage:
                claim.recipient = item.author
            claim.save()
            messages.success(request, "Your message has been sent safely.")
            return redirect("lost_found:detail", pk=item.pk)
    else:
        claim_form = LostItemClaimForm()

    return render(
        request,
        "lost_found/item_detail.html",
        {
            "page_title": item.title,
            "item": item,
            "claims": claims,
            "claim_form": claim_form,
            "can_manage": can_manage,
            "reply_to_claim": reply_to_claim,
        },
    )


@login_required
def lost_found_toggle_resolved(request, pk):
    if request.method != "POST":
        return HttpResponseForbidden("Method not allowed.")

    item = get_object_or_404(LostItem, pk=pk)
    if request.user != item.author and not request.user.is_staff:
        return HttpResponseForbidden("You do not have permission to update this item.")

    if item.status == LostItem.Status.RESOLVED:
        item.mark_reopened()
        messages.info(request, "Item marked as Active again.")
    else:
        item.mark_resolved()
        messages.success(request, "Item marked as Resolved.")

    return redirect("lost_found:detail", pk=item.pk)