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
            "important_queries",
            "notes",
        ]
        widgets = {
            "important_queries": forms.Textarea(
                attrs={"rows": 8, "class": "font-monospace", "placeholder": "Paste important SQL here"}
            ),
            "notes": forms.Textarea(attrs={"rows": 5, "placeholder": "Anything else about this CR"}),
        }

    def clean_cr_number(self):
        return self.cleaned_data["cr_number"].strip().upper()

    def _joined(self, list_name, fallback_field):
        values = [item.strip() for item in self.data.getlist(list_name) if item.strip()]
        if values:
            return "\n".join(values)
        return (self.data.get(fallback_field) or "").strip()

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.logic_number = self._joined("logic_items", "logic_number")
        obj.procedure = self._joined("procedure_items", "procedure")
        obj.tables_changed = self._joined("table_items", "tables_changed")
        if commit:
            obj.save()
        return obj

    def repeat_values(self, list_name, instance_values):
        if self.is_bound:
            values = [item.strip() for item in self.data.getlist(list_name)]
            return values or [""]
        return instance_values or [""]

    @property
    def logic_values(self):
        instance_values = self.instance.logic_list if self.instance.pk else []
        return self.repeat_values("logic_items", instance_values)

    @property
    def procedure_values(self):
        instance_values = self.instance.procedure_list if self.instance.pk else []
        return self.repeat_values("procedure_items", instance_values)

    @property
    def table_values(self):
        instance_values = self.instance.tables_list if self.instance.pk else []
        return self.repeat_values("table_items", instance_values)
