from django import forms
from .models import NotificationPreference


class NotificationPreferenceForm(forms.ModelForm):
    class Meta:
        model = NotificationPreference
        fields = [
            "email_frequency",
            "notify_lost_found",
            "notify_academics",
            "notify_events",
            "notify_opportunities",
        ]
        widgets = {
            "email_frequency": forms.Select(attrs={"class": "form-select form-select-sm"}),
            "notify_lost_found": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "notify_academics": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "notify_events": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "notify_opportunities": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }