from django.contrib import messages
from django.urls import reverse, reverse_lazy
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
from projects.forms import ProjectForm
from projects.models import Project


class ProjectListView(
    LoginRequired, ActiveOnlyMixin, SearchFilterMixin, PaginationMixin, CsvExportMixin, ListView
):
    model = Project
    template_name = "projects/list.html"
    context_object_name = "projects"
    search_fields = ["name", "code", "notes"]
    filter_fields = ["status"]
    sort_map = {
        "updated": "-updated_at",
        "created": "-created_at",
        "title": "name",
        "code": "code",
    }
    csv_filename = "projects.csv"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_choices"] = Project.Status.choices
        return context

    def get_csv_headers(self):
        return ["Code", "Name", "Status", "Updated"]

    def get_csv_row(self, obj):
        return [obj.code, obj.name, obj.status, obj.updated_at]


class ProjectDetailView(LoginRequired, ViewTrackingMixin, DetailView):
    model = Project
    template_name = "projects/detail.html"
    context_object_name = "project"
    entity_type = "project"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["milestone_crs"] = self.object.milestone_crs.filter(is_archived=False)
        context["packages"] = self.object.packages.all()
        return context


class ProjectCreateView(LoginRequired, WorkHubFormMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = "projects/form.html"
    entity_type = "project"
    activity_action = "created"
    success_message = "Project created."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "New Project"
        return context


class ProjectUpdateView(LoginRequired, WorkHubFormMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = "projects/form.html"
    entity_type = "project"
    activity_action = "updated"
    success_message = "Project updated."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Edit {self.object.name}"
        return context


class ProjectDeleteView(LoginRequired, DeleteView):
    model = Project
    template_name = "includes/confirm_delete.html"
    success_url = reverse_lazy("projects:list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "object_label": str(self.object),
                "warning": "This permanently deletes the project and its milestone CRs. This cannot be undone.",
                "cancel_url": self.object.get_absolute_url(),
            }
        )
        return context

    def form_valid(self, form):
        log_activity("deleted", "project", self.object.pk, f"Deleted {self.object}")
        messages.success(self.request, "Project permanently deleted.")
        return super().form_valid(form)


class ProjectArchiveView(ArchiveView):
    model = Project
    entity_type = "project"
    success_url_name = "projects:list"


class ProjectUnarchiveView(UnarchiveView):
    model = Project
    entity_type = "project"
    success_url_name = "projects:list"
