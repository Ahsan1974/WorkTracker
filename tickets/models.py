from django.db import models
from django.urls import reverse

from core.models import ArchivableModel


class Ticket(ArchivableModel):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In Progress"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"

    ticket_number = models.CharField(max_length=50, unique=True, db_index=True)
    title = models.CharField(max_length=300, db_index=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )
    findings = models.TextField(
        blank=True,
        help_text="Your investigation notes and findings for this ticket.",
    )

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.ticket_number} — {self.title}"

    def get_absolute_url(self):
        return reverse("tickets:detail", kwargs={"pk": self.pk})
