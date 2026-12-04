from django import forms

from apps.core.models import Category, Department
from .models import StudyResource


class StudyResourceForm(forms.ModelForm):
    class Meta:
        model = StudyResource
        fields = [
            "scope",
            "resource_type",
            "title",
            "category",
            "department",
            "degree_program",
            "semester",
            "subject_name",
            "target_university_name",
            "program_name",
            "test_name",
            "resource_year",
            "description",
            "file",
            "external_url",
        ]
        widgets = {
            "scope": forms.Select(attrs={"class": "form-select"}),
            "resource_type": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Data Structures Midterm Past Paper or CS-201 Lecture Notes",
                }
            ),
            "category": forms.Select(attrs={"class": "form-select"}),
            "department": forms.Select(attrs={"class": "form-select"}),
            "degree_program": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., BSCS, BSSE, BBA"}
            ),
            "semester": forms.NumberInput(
                attrs={"class": "form-control", "min": 1, "max": 12, "placeholder": "1–8"}
            ),
            "subject_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Data Structures, Calculus II",
                }
            ),
            "target_university_name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., NUST, FAST, UET"}
            ),
            "program_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Computing, Engineering",
                }
            ),
            "test_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., NET, FAST Entry Test, ECAT",
                }
            ),
            "resource_year": forms.NumberInput(
                attrs={"class": "form-control", "min": 1990, "max": 2035, "placeholder": "2025"}
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Summary of topics, exam session (Mid/Final), or helpful context.",
                }
            ),
            "file": forms.ClearableFileInput(
                attrs={
                    "class": "form-control",
                    "accept": ".pdf,.doc,.docx,.ppt,.pptx,.txt",
                }
            ),
            "external_url": forms.URLInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "https://... (optional if uploading a file)",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        fixed_scope = kwargs.pop("fixed_scope", None)
        super().__init__(*args, **kwargs)

        self.fields["category"].queryset = Category.objects.filter(
            section__in=[Category.Section.STUDY, Category.Section.ENTRY_TEST],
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

        if fixed_scope in (
            StudyResource.Scope.COURSE_STUDY,
            StudyResource.Scope.ENTRY_TEST,
        ):
            self.fields["scope"].initial = fixed_scope
            self.fields["scope"].widget = forms.HiddenInput()