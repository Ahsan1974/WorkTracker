from django.db import models
from django.urls import reverse
from django.utils import timezone

from core.models import TimeStampedModel


class TaskQuerySet(models.QuerySet):
    def open(self):
        return self.exclude(status__in=[Task.Status.DONE, Task.Status.CANCELLED])

    def due_today(self):
        today = timezone.localdate()
        return self.open().filter(due_date=today)

    def overdue(self):
        today = timezone.localdate()
        return self.open().filter(due_date__lt=today)

    def upcoming(self):
        today = timezone.localdate()
        return self.open().filter(due_date__gt=today)


class Task(TimeStampedModel):
    class Status(models.TextChoices):
        TODO = "todo", "Todo"
        IN_PROGRESS = "in_progress", "In Progress"
        DONE = "done", "Done"
        CANCELLED = "cancelled", "Cancelled"

    title = models.CharField(max_length=200, db_index=True)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.TODO,
        db_index=True,
    )
    due_date = models.DateField(null=True, blank=True, db_index=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    objects = TaskQuerySet.as_manager()

    class Meta:
        ordering = ["status", "due_date", "-updated_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("tasks:detail", kwargs={"pk": self.pk})

    @property
    def is_overdue(self):
        if not self.due_date:
            return False
        if self.status in {self.Status.DONE, self.Status.CANCELLED}:
            return False
        return self.due_date < timezone.localdate()

    @property
    def overdue_days(self):
        if not self.is_overdue:
            return 0
        return (timezone.localdate() - self.due_date).days

    def mark_done(self):
        self.status = self.Status.DONE
        self.completed_at = timezone.now()
        self.save(update_fields=["status", "completed_at", "updated_at"])
