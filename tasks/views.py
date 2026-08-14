from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from activity.utils import log_activity
from core.mixins import LoginRequired, PaginationMixin, SearchFilterMixin, ViewTrackingMixin
from core.views_mixins import CsvExportMixin, WorkHubFormMixin, maybe_complete_task
from tasks.forms import TaskForm
from tasks.models import Task


class TaskListView(LoginRequired, SearchFilterMixin, PaginationMixin, CsvExportMixin, ListView):
    model = Task
    template_name = "tasks/list.html"
    context_object_name = "tasks"
    search_fields = ["title", "description"]
    filter_fields = ["status"]
    date_filter_field = "due_date"
    sort_map = {
        "updated": "-updated_at",
        "created": "-created_at",
        "due": "due_date",
        "title": "title",
    }
    default_sort = "due"
    csv_filename = "tasks.csv"

    def get_queryset(self):
        qs = super().get_queryset()
        bucket = self.request.GET.get("bucket")
        if bucket == "today":
            qs = qs.filter(pk__in=Task.objects.due_today().values("pk"))
        elif bucket == "overdue":
            qs = qs.filter(pk__in=Task.objects.overdue().values("pk"))
        elif bucket == "upcoming":
            qs = qs.filter(pk__in=Task.objects.upcoming().values("pk"))
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_choices"] = Task.Status.choices
        context["due_today_count"] = Task.objects.due_today().count()
        context["overdue_count"] = Task.objects.overdue().count()
        context["upcoming_count"] = Task.objects.upcoming().count()
        context["bucket"] = self.request.GET.get("bucket", "")
        return context

    def get_csv_headers(self):
        return ["Title", "Status", "Due", "Updated"]

    def get_csv_row(self, obj):
        return [obj.title, obj.status, obj.due_date, obj.updated_at]


class TaskDetailView(LoginRequired, ViewTrackingMixin, DetailView):
    model = Task
    template_name = "tasks/detail.html"
    context_object_name = "task"
    entity_type = "task"


class TaskCreateView(LoginRequired, WorkHubFormMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = "tasks/form.html"
    entity_type = "task"
    activity_action = "created"
    success_message = "Task saved."

    def form_valid(self, form):
        response = super().form_valid(form)
        maybe_complete_task(self.object)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "New Task"
        return context


class TaskUpdateView(LoginRequired, WorkHubFormMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = "tasks/form.html"
    entity_type = "task"
    activity_action = "updated"
    success_message = "Task updated."

    def form_valid(self, form):
        response = super().form_valid(form)
        maybe_complete_task(self.object)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Edit {self.object.title}"
        return context


class TaskCompleteView(LoginRequired, View):
    def post(self, request, pk):
        task = get_object_or_404(Task, pk=pk)
        task.mark_done()
        log_activity("completed", "task", task.pk, f"Completed {task}")
        messages.success(request, "Task marked as done.")
        return redirect(request.POST.get("next") or "tasks:list")


class TaskDeleteView(LoginRequired, DeleteView):
    model = Task
    template_name = "includes/confirm_delete.html"
    success_url = reverse_lazy("tasks:list")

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
        log_activity("deleted", "task", self.object.pk, f"Deleted task {self.object}")
        messages.success(self.request, "Task permanently deleted.")
        return super().form_valid(form)
