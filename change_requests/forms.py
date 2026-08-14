from django import forms

from change_requests.models import ChangeRequest
from core.mixins import BootstrapFormMixin


class ChangeRequestForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ChangeRequest
        fields = [
            "cr_number",
            "title",
            "status",
            "logic_number",
            "procedure",
            "tables_changed",
            "important_queries",
            "notes",
        ]
        widgets = {
            "tables_changed": forms.Textarea(attrs={"rows": 3, "placeholder": "Table names you changed"}),
            "important_queries": forms.Textarea(
                attrs={"rows": 8, "class": "font-monospace", "placeholder": "Paste important SQL here"}
            ),
            "notes": forms.Textarea(attrs={"rows": 5, "placeholder": "Anything else about this CR"}),
        }

    def clean_cr_number(self):
        return self.cleaned_data["cr_number"].strip().upper()
