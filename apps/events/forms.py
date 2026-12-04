from django import forms

from apps.core.models import Category, Department
from .models import CampusEvent


class CampusEventForm(forms.ModelForm):
    class Meta:
        model = CampusEvent
        fields = [
            "kind",
            "title",
            "category",
            "department",
            "venue",
            "event_date",
            "start_time",
            "registration_url",
            "is_official_or_society",
            "summary",
        ]
        widgets = {
            "kind": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "department": forms.Select(attrs={"class": "form-select"}),
            "venue": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Auditorium, CS Block"}),
            "event_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "start_time": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
            "registration_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://..."}),
            "is_official_or_society": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "summary": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = Category.objects.filter(
            section=Category.Section.EVENTS, is_active=True
        )
        self.fields["category"].required = False
        if user and getattr(user, "university_id", None):
            self.fields["department"].queryset = Department.objects.filter(
                university_id=user.university_id
            )
        else:
            self.fields["department"].queryset = Department.objects.all()
        self.fields["department"].required = False