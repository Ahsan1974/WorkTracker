from datetime import timedelta

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from change_requests.models import ChangeRequest
from core.forms import CabNoteForm, LoginCredentialForm, ReminderForm
from core.mixins import LoginRequired, PaginationMixin, SearchFilterMixin
from core.models import CabNote, LoginCredential, PackageEntry, Reminder
from core.vault import VaultRequiredMixin, check_vault_password, lock_vault, unlock_vault, vault_is_unlocked
from core.views_mixins import WorkHubFormMixin
from knowledge.models import Command
from projects.models import Project
from tickets.models import Ticket


def handler403(request, exception=None):
    return render(request, "errors/403.html", status=403)


def handler404(request, exception=None):
    return render(request, "errors/404.html", status=404)


def handler500(request):
    return render(request, "errors/500.html", status=500)


def archive(request):
    context = {
        "projects": Project.objects.filter(is_archived=True)[:50],
        "tickets": Ticket.objects.filter(is_archived=True)[:50],
        "change_requests": ChangeRequest.objects.filter(is_archived=True)[:50],
        "commands": Command.objects.filter(is_archived=True)[:50],
    }
    return render(request, "core/archive.html", context)


class PackageAddView(View):
    def post(self, request):
        number = (request.POST.get("number") or "").strip()
        kind = request.POST.get("kind")
        pk = request.POST.get("pk")
        next_url = request.POST.get("next") or "/"
        if not number:
            messages.error(request, "Enter a package number.")
            return redirect(next_url)
        entry = PackageEntry(number=number)
        try:
            if kind == "project":
                entry.project = get_object_or_404(Project, pk=pk)
            elif kind == "cr":
                entry.change_request = get_object_or_404(ChangeRequest, pk=pk)
            elif kind == "ticket":
                entry.ticket = get_object_or_404(Ticket, pk=pk)
            else:
                messages.error(request, "Unknown record type.")
                return redirect(next_url)
        except ValueError:
            messages.error(request, "Invalid record.")
            return redirect(next_url)
        entry.save()
        messages.success(request, f"Package {number} added.")
        return redirect(next_url)


class PackageDeleteView(View):
    def post(self, request, pk):
        entry = get_object_or_404(PackageEntry, pk=pk)
        next_url = request.POST.get("next") or "/"
        number = entry.number
        entry.delete()
        messages.success(request, f"Package {number} removed.")
        return redirect(next_url)


class ReminderListView(LoginRequired, SearchFilterMixin, PaginationMixin, ListView):
    model = Reminder
    template_name = "core/alert_list.html"
    context_object_name = "reminders"
    search_fields = ["title", "notes"]
    default_sort = "updated"

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.GET.get("show") != "done":
            qs = qs.filter(is_done=False)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["upcoming"] = Reminder.objects.filter(is_done=False, remind_at__gte=timezone.now()).order_by("remind_at")[:8]
        context["show_done"] = self.request.GET.get("show") == "done"
        return context


class ReminderCreateView(LoginRequired, WorkHubFormMixin, CreateView):
    model = Reminder
    form_class = ReminderForm
    template_name = "core/alert_form.html"
    success_url = reverse_lazy("core:alert-list")
    success_message = "Alert saved. Keep workhub open to receive the notification."
    entity_type = "reminder"
    activity_action = "created"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "New alert"
        return context


class ReminderUpdateView(LoginRequired, WorkHubFormMixin, UpdateView):
    model = Reminder
    form_class = ReminderForm
    template_name = "core/alert_form.html"
    success_url = reverse_lazy("core:alert-list")
    success_message = "Alert updated."
    entity_type = "reminder"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Edit alert"
        return context


class ReminderDeleteView(LoginRequired, DeleteView):
    model = Reminder
    template_name = "includes/confirm_delete.html"
    success_url = reverse_lazy("core:alert-list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["object_label"] = self.object.title
        context["warning"] = "This alert will be removed."
        context["cancel_url"] = reverse_lazy("core:alert-list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Alert deleted.")
        return super().form_valid(form)


class ReminderCompleteView(LoginRequired, View):
    def post(self, request, pk):
        reminder = get_object_or_404(Reminder, pk=pk)
        reminder.is_done = True
        reminder.save(update_fields=["is_done", "updated_at"])
        messages.success(request, "Alert marked done.")
        return redirect(request.POST.get("next") or "core:alert-list")


def upcoming_alerts_json(request):
    now = timezone.now()
    window_end = now + timedelta(hours=24)
    rows = Reminder.objects.filter(is_done=False, remind_at__lte=window_end).order_by("remind_at")[:40]
    payload = []
    for item in rows:
        payload.append(
            {
                "id": item.pk,
                "title": item.title,
                "notes": item.notes,
                "remind_at": item.remind_at.isoformat(),
                "notify_at": item.notify_at.isoformat(),
                "notify_minutes_before": item.notify_minutes_before,
                "url": "/alerts/",
            }
        )
    return JsonResponse({"reminders": payload})


class ReminderNotifiedView(LoginRequired, View):
    def post(self, request, pk):
        reminder = get_object_or_404(Reminder, pk=pk)
        if not reminder.notified_at:
            reminder.notified_at = timezone.now()
            reminder.save(update_fields=["notified_at", "updated_at"])
        return JsonResponse({"ok": True})


class CabNoteListView(LoginRequired, SearchFilterMixin, PaginationMixin, ListView):
    model = CabNote
    template_name = "core/cab_list.html"
    context_object_name = "notes"
    search_fields = ["title", "notes"]
    default_sort = "updated"


class CabNoteDetailView(LoginRequired, DetailView):
    model = CabNote
    template_name = "core/cab_detail.html"
    context_object_name = "note"


class CabNoteCreateView(LoginRequired, WorkHubFormMixin, CreateView):
    model = CabNote
    form_class = CabNoteForm
    template_name = "core/cab_form.html"
    success_message = "CAB note saved."
    entity_type = "cab"
    activity_action = "created"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "New CAB note"
        return context


class CabNoteUpdateView(LoginRequired, WorkHubFormMixin, UpdateView):
    model = CabNote
    form_class = CabNoteForm
    template_name = "core/cab_form.html"
    success_message = "CAB note updated."
    entity_type = "cab"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Edit CAB note"
        return context


class CabNoteDeleteView(LoginRequired, DeleteView):
    model = CabNote
    template_name = "includes/confirm_delete.html"
    success_url = reverse_lazy("core:cab-list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["object_label"] = self.object.title
        context["warning"] = "This CAB note will be permanently deleted."
        context["cancel_url"] = self.object.get_absolute_url()
        return context

    def form_valid(self, form):
        messages.success(self.request, "CAB note deleted.")
        return super().form_valid(form)


def _safe_credential_next(value):
    if value and value.startswith("/credentials"):
        return value
    return reverse("core:credential-list")


class CredentialUnlockView(View):
    def get(self, request):
        if vault_is_unlocked(request):
            return redirect(_safe_credential_next(request.GET.get("next")))
        return render(
            request,
            "core/credential_unlock.html",
            {"next_url": request.GET.get("next", "")},
        )

    def post(self, request):
        next_url = _safe_credential_next(request.POST.get("next") or request.GET.get("next"))
        if check_vault_password(request.POST.get("password") or ""):
            unlock_vault(request)
            return redirect(next_url)
        messages.error(request, "Wrong password.")
        return render(request, "core/credential_unlock.html", {"next_url": next_url})


class CredentialLockView(View):
    def post(self, request):
        lock_vault(request)
        messages.success(request, "Login credentials locked.")
        return redirect("core:credential-unlock")


class CredentialListView(LoginRequired, VaultRequiredMixin, SearchFilterMixin, PaginationMixin, ListView):
    model = LoginCredential
    template_name = "core/credential_list.html"
    context_object_name = "credentials"
    search_fields = ["system_name", "username", "url", "notes"]
    default_sort = "title"
    sort_map = {
        "updated": "-updated_at",
        "created": "-created_at",
        "title": "system_name",
    }


class CredentialCreateView(LoginRequired, VaultRequiredMixin, WorkHubFormMixin, CreateView):
    model = LoginCredential
    form_class = LoginCredentialForm
    template_name = "core/credential_form.html"
    success_url = reverse_lazy("core:credential-list")
    success_message = "Credential saved."
    entity_type = "credential"
    activity_action = "created"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "New credential"
        return context


class CredentialUpdateView(LoginRequired, VaultRequiredMixin, WorkHubFormMixin, UpdateView):
    model = LoginCredential
    form_class = LoginCredentialForm
    template_name = "core/credential_form.html"
    success_url = reverse_lazy("core:credential-list")
    success_message = "Credential updated."
    entity_type = "credential"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Edit credential"
        return context


class CredentialDeleteView(LoginRequired, VaultRequiredMixin, DeleteView):
    model = LoginCredential
    template_name = "includes/confirm_delete.html"
    success_url = reverse_lazy("core:credential-list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["object_label"] = self.object.system_name
        context["warning"] = "This login will be removed from workhub."
        context["cancel_url"] = reverse_lazy("core:credential-list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Credential deleted.")
        return super().form_valid(form)
