from django import forms

from core.mixins import BootstrapFormMixin
from projects.models import Project


class ProjectForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Project
        fields = ["name", "code", "status", "notes"]
        widgets = {"notes": forms.Textarea(attrs={"rows": 6, "placeholder": "Notes for this project..."})}

    def clean_code(self):
        return self.cleaned_data["code"].strip().upper()
