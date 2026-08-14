from django import forms

from core.mixins import BootstrapFormMixin
from core.models import CabNote, Reminder


class ReminderForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Reminder
        fields = ["title", "remind_at", "notify_minutes_before", "notes"]
        widgets = {
            "remind_at": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional context for the meeting or reminder"}),
        }
        help_texts = {
            "notify_minutes_before": "Browser notification fires this many minutes before the time (15–20 is typical).",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["remind_at"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["notify_minutes_before"].initial = 15
        self.fields["notify_minutes_before"].widget.attrs.update({"min": 5, "max": 120})
        if self.instance and self.instance.pk and self.instance.remind_at:
            from django.utils import timezone as dj_tz

            local = dj_tz.localtime(self.instance.remind_at)
            self.initial["remind_at"] = local.strftime("%Y-%m-%dT%H:%M")


class CabNoteForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = CabNote
        fields = ["title", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 10, "placeholder": "CAB notes, decisions, attendees, outcomes…"}),
        }
