from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from activity.utils import log_activity
from core.mixins import (
    ActiveOnlyMixin,
    ArchiveView,
    LoginRequired,
    PaginationMixin,
    SearchFilterMixin,
    UnarchiveView,
    ViewTrackingMixin,
)
from core.views_mixins import CsvExportMixin, WorkHubFormMixin
from knowledge.forms import CommandForm
from knowledge.models import Command


class CommandListView(
    LoginRequired, ActiveOnlyMixin, SearchFilterMixin, PaginationMixin, CsvExportMixin, ListView
):
    model = Command
    template_name = "knowledge/command_list.html"
    context_object_name = "commands"
    search_fields = ["title", "command", "description", "category"]
    filter_fields = ["category"]
    sort_map = {
        "updated": "-updated_at",
        "created": "-created_at",
        "title": "title",
    }
    csv_filename = "commands.csv"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Command.Category.choices
        context["active_category"] = self.request.GET.get("category", "")
        return context

    def get_csv_headers(self):
        return ["Title", "Category", "Command", "Updated"]

    def get_csv_row(self, obj):
        return [obj.title, obj.category, obj.command, obj.updated_at]


class CommandDetailView(LoginRequired, ViewTrackingMixin, DetailView):
    model = Command
    template_name = "knowledge/command_detail.html"
    context_object_name = "command"
    entity_type = "command"


class CommandCreateView(LoginRequired, WorkHubFormMixin, CreateView):
    model = Command
    form_class = CommandForm
    template_name = "knowledge/command_form.html"
    entity_type = "command"
    activity_action = "created"
    success_message = "Command added."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "New Command"
        return context


class CommandUpdateView(LoginRequired, WorkHubFormMixin, UpdateView):
    model = Command
    form_class = CommandForm
    template_name = "knowledge/command_form.html"
    entity_type = "command"
    activity_action = "updated"
    success_message = "Command updated."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Edit {self.object.title}"
        return context


class CommandDeleteView(LoginRequired, DeleteView):
    model = Command
    template_name = "includes/confirm_delete.html"
    success_url = reverse_lazy("knowledge:command-list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "object_label": str(self.object),
                "warning": "This action cannot be undone.",
                "cancel_url": self.object.get_absolute_url(),
            }
        )
        return context

    def form_valid(self, form):
        log_activity("deleted", "command", self.object.pk, f"Deleted command {self.object}")
        messages.success(self.request, "Command permanently deleted.")
        return super().form_valid(form)


class CommandArchiveView(ArchiveView):
    model = Command
    entity_type = "command"
    success_url_name = "knowledge:command-list"


class CommandUnarchiveView(UnarchiveView):
    model = Command
    entity_type = "command"
    success_url_name = "knowledge:command-list"
