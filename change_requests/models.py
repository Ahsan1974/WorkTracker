from django.db import models
from django.urls import reverse

from core.models import ArchivableModel


class ChangeRequest(ArchivableModel):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In Progress"
        TESTING = "testing", "Testing"
        DEPLOYED = "deployed", "Deployed"
        CLOSED = "closed", "Closed"

    cr_number = models.CharField(max_length=50, unique=True, db_index=True)
    title = models.CharField(max_length=300, db_index=True)
    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="milestone_crs",
    )
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )
    logic_number = models.TextField(blank=True)
    procedure = models.TextField(blank=True)
    tables_changed = models.TextField(
        blank=True,
        help_text="Tables you changed for this CR.",
    )
    important_queries = models.TextField(
        blank=True,
        help_text="SQL you ran while working this CR.",
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "Change Request"

    def __str__(self):
        return f"{self.cr_number} — {self.title}"

    def get_absolute_url(self):
        return reverse("change_requests:detail", kwargs={"pk": self.pk})

    @property
    def is_milestone(self):
        return self.project_id is not None

    @staticmethod
    def _split_lines(value):
        return [line.strip() for line in (value or "").splitlines() if line.strip()]

    @property
    def logic_list(self):
        return self._split_lines(self.logic_number)

    @property
    def procedure_list(self):
        return self._split_lines(self.procedure)

    @property
    def tables_list(self):
        return self._split_lines(self.tables_changed)
