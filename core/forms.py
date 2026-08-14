from django import forms

from core.mixins import BootstrapFormMixin
from core.models import CabNote, LoginCredential, Reminder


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


class LoginCredentialForm(BootstrapFormMixin, forms.ModelForm):
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password", "placeholder": "System password"}),
    )

    class Meta:
        model = LoginCredential
        fields = ["system_name", "username", "url", "notes"]
        widgets = {
            "system_name": forms.TextInput(attrs={"placeholder": "VPN, Jira, Oracle, email…"}),
            "username": forms.TextInput(attrs={"autocomplete": "off"}),
            "url": forms.URLInput(attrs={"placeholder": "https://…"}),
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional notes"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["password"].help_text = "Leave blank to keep the current password."
        else:
            self.fields["password"].required = True

    def clean_password(self):
        value = self.cleaned_data.get("password")
        if not self.instance.pk and not value:
            raise forms.ValidationError("Enter the password for this system.")
        return value

    def save(self, commit=True):
        obj = super().save(commit=False)
        raw = self.cleaned_data.get("password")
        if raw:
            obj.set_secret(raw)
        if commit:
            obj.save()
        return obj
