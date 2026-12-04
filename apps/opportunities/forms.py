from django import forms

from apps.core.models import Department
from .models import Opportunity


class OpportunityForm(forms.ModelForm):
    class Meta:
        model = Opportunity
        fields = [
            "opportunity_type",
            "work_mode",
            "title",
            "organization_name",
            "location_text",
            "department",
            "eligibility_text",
            "application_deadline",
            "application_url",
            "description",
        ]
        widgets = {
            "opportunity_type": forms.Select(attrs={"class": "form-select"}),
            "work_mode": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "organization_name": forms.TextInput(attrs={"class": "form-control"}),
            "location_text": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Islamabad / Remote"}),
            "department": forms.Select(attrs={"class": "form-select"}),
            "eligibility_text": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., BSCS 5th+ semester"}),
            "application_deadline": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "application_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://..."}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user and getattr(user, "university_id", None):
            self.fields["department"].queryset = Department.objects.filter(
                university_id=user.university_id
            )
        else:
            self.fields["department"].queryset = Department.objects.all()
        self.fields["department"].required = False