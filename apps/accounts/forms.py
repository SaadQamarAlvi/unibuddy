from django import forms
from apps.core.models import Department, University
from .models import User


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["full_name", "university", "department"]
        widgets = {
            "full_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Ayesha Khan",
                }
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
