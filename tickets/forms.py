from django import forms

from core.mixins import BootstrapFormMixin
from tickets.models import Ticket


class TicketForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["ticket_number", "title", "status", "findings"]
        widgets = {
            "findings": forms.Textarea(
                attrs={"rows": 10, "placeholder": "Write your findings, investigation, and resolution here..."}
            ),
        }

    def clean_ticket_number(self):
        return self.cleaned_data["ticket_number"].strip().upper()
