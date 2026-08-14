from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)

    class Meta:
        abstract = True


class ArchivableModel(TimeStampedModel):
    is_archived = models.BooleanField(default=False, db_index=True)
    archived_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True

    @property
    def days_in_archive(self):
        if not self.archived_at:
            return 0
        return (timezone.now() - self.archived_at).days

    @property
    def archive_days_remaining(self):
        return max(0, 30 - self.days_in_archive)


class Priority(models.TextChoices):
    LOW = "low", "Low"
    MEDIUM = "medium", "Medium"
    HIGH = "high", "High"
    CRITICAL = "critical", "Critical"


class Tag(TimeStampedModel):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=80, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:80]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("core:tag-detail", kwargs={"slug": self.slug})


class PackageEntry(TimeStampedModel):
    number = models.CharField(max_length=120)
    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="packages",
    )
    change_request = models.ForeignKey(
        "change_requests.ChangeRequest",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="packages",
    )
    ticket = models.ForeignKey(
        "tickets.Ticket",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="packages",
    )

    class Meta:
        ordering = ["created_at"]
        verbose_name = "Package"
        verbose_name_plural = "Packages"

    def __str__(self):
        return self.number
