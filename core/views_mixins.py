from django.contrib import messages
from django.shortcuts import redirect

from activity.utils import log_activity


class WorkHubFormMixin:
    entity_type = ""
    activity_action = "saved"
    success_message = "Saved successfully."

    def form_valid(self, form):
        self.object = form.save()
        if self.entity_type:
            log_activity(
                self.activity_action,
                self.entity_type,
                self.object.pk,
                f"{self.object}",
            )
        messages.success(self.request, self.success_message)
        return redirect(self.get_success_url())


class CsvExportMixin:
    csv_filename = "export.csv"

    def get(self, request, *args, **kwargs):
        if request.GET.get("export") == "csv":
            from core.exports import csv_response

            queryset = self.get_queryset()
            return csv_response(
                self.csv_filename,
                self.get_csv_headers(),
                (self.get_csv_row(obj) for obj in queryset),
            )
        return super().get(request, *args, **kwargs)

    def get_csv_headers(self):
        return []

    def get_csv_row(self, obj):
        return []


def maybe_complete_task(task, previous_status=None):
    from tasks.models import Task

    from django.utils import timezone

    if task.status == Task.Status.DONE and not task.completed_at:
        task.completed_at = timezone.now()
        task.save(update_fields=["completed_at", "updated_at"])
    elif task.status != Task.Status.DONE and task.completed_at:
        task.completed_at = None
        task.save(update_fields=["completed_at", "updated_at"])
