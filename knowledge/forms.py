from django import forms

from core.mixins import BootstrapFormMixin
from knowledge.models import Command


class CommandForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Command
        fields = ["title", "command", "category", "description"]
        widgets = {
            "command": forms.Textarea(attrs={"rows": 4, "class": "font-monospace"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }
        help_texts = {
            "command": "Do not store passwords, API keys, private keys, or production credentials.",
        }
