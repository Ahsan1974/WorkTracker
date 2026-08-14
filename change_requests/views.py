from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from activity.utils import log_activity
from change_requests.forms import ChangeRequestForm
from change_requests.models import ChangeRequest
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
from projects.models import Project


class CRListView(
    LoginRequired, ActiveOnlyMixin, SearchFilterMixin, PaginationMixin, CsvExportMixin, ListView
):
    model = ChangeRequest
    template_name = "change_requests/list.html"
    context_object_name = "change_requests"
    search_fields = [
        "cr_number",
        "title",
        "logic_number",
        "procedure",
        "tables_changed",
        "important_queries",
        "notes",
    ]
    filter_fields = ["status"]
    sort_map = {
        "updated": "-updated_at",
        "created": "-created_at",
        "title": "title",
        "number": "cr_number",
    }
    csv_filename = "change_requests.csv"

    def get_queryset(self):
        return super().get_queryset().filter(project__isnull=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_choices"] = ChangeRequest.Status.choices
        return context

    def get_csv_headers(self):
        return ["CR", "Title", "Status", "Logic", "Procedure", "Updated"]

    def get_csv_row(self, obj):
        return [obj.cr_number, obj.title, obj.status, ", ".join(obj.logic_list), ", ".join(obj.procedure_list), obj.updated_at]


class CRDetailView(LoginRequired, ViewTrackingMixin, DetailView):
    model = ChangeRequest
    template_name = "change_requests/detail.html"
    context_object_name = "cr"
    entity_type = "change_request"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["packages"] = self.object.packages.all()
        return context


class CRCreateView(LoginRequired, WorkHubFormMixin, CreateView):
    model = ChangeRequest
    form_class = ChangeRequestForm
    template_name = "change_requests/form.html"
    entity_type = "change_request"
    activity_action = "created"
    success_message = "Change request saved."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "New Change Request"
        return context


class MilestoneCRCreateView(LoginRequired, WorkHubFormMixin, CreateView):
    model = ChangeRequest
    form_class = ChangeRequestForm
    template_name = "change_requests/form.html"
    entity_type = "change_request"
    activity_action = "created"
    success_message = "Milestone CR added to project."

    def dispatch(self, request, *args, **kwargs):
        self.project = get_object_or_404(Project, pk=kwargs["project_id"], is_archived=False)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.project = self.project
        return super().form_valid(form)

    def get_success_url(self):
        return self.project.get_absolute_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Milestone CR — {self.project.code}"
        context["project"] = self.project
        return context


class CRUpdateView(LoginRequired, WorkHubFormMixin, UpdateView):
    model = ChangeRequest
    form_class = ChangeRequestForm
    template_name = "change_requests/form.html"
    entity_type = "change_request"
    activity_action = "updated"
    success_message = "CR updated."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Edit {self.object.cr_number}"
        return context


class CRDeleteView(LoginRequired, DeleteView):
    model = ChangeRequest
    template_name = "includes/confirm_delete.html"

    def get_success_url(self):
        if self.object.project_id:
            return self.object.project.get_absolute_url()
        return reverse_lazy("change_requests:list")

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
        log_activity("deleted", "change_request", self.object.pk, f"Deleted {self.object}")
        messages.success(self.request, "Change request permanently deleted.")
        return super().form_valid(form)


class CRArchiveView(ArchiveView):
    model = ChangeRequest
    entity_type = "change_request"
    success_url_name = "change_requests:list"


class CRUnarchiveView(UnarchiveView):
    model = ChangeRequest
    entity_type = "change_request"
    success_url_name = "change_requests:list"
