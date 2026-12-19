import re
from django import forms
from apps.core.models import Department, University
from .models import User

PHONE_RE = re.compile(r"^\+?[0-9]{10,15}$")


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["full_name", "phone_number", "university", "department"]
        widgets = {
            "full_name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., Saad Qamar Alvi"}
            ),
            "phone_number": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., +923001234567"}
            ),
            "university": forms.Select(attrs={"class": "form-select"}),
            "department": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["university"].queryset = University.objects.filter(is_active=True)
        self.fields["university"].required = True
        self.fields["department"].queryset = Department.objects.select_related(
            "university"
        ).all()

    def clean_phone_number(self):
        raw = (self.cleaned_data.get("phone_number") or "").strip().replace(" ", "").replace("-", "")
        if raw and not PHONE_RE.match(raw):
            raise forms.ValidationError("Enter a valid mobile number (10–15 digits, optional +).")
        return raw


class PhoneOTPRequestForm(forms.Form):
    phone_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "+923001234567"}
        ),
    )

    def clean_phone_number(self):
        raw = (self.cleaned_data.get("phone_number") or "").strip().replace(" ", "").replace("-", "")
        if not PHONE_RE.match(raw):
            raise forms.ValidationError("Enter a valid mobile number (10–15 digits, optional +).")
        return raw


class PhoneOTPVerifyForm(forms.Form):
    code = forms.CharField(
        max_length=6,
        min_length=6,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "6-digit OTP",
                "inputmode": "numeric",
                "autocomplete": "one-time-code",
            }
        ),
    )

    def clean_code(self):
        code = (self.cleaned_data.get("code") or "").strip()
        if not code.isdigit() or len(code) != 6:
            raise forms.ValidationError("Enter the 6-digit numeric OTP code.")
        return code