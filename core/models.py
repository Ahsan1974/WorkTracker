from datetime import timedelta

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


class Reminder(TimeStampedModel):
    title = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    remind_at = models.DateTimeField(db_index=True)
    notify_minutes_before = models.PositiveSmallIntegerField(default=15)
    is_done = models.BooleanField(default=False, db_index=True)
    notified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["remind_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:alert-list")

    @property
    def notify_at(self):
        return self.remind_at - timedelta(minutes=self.notify_minutes_before)


class CabNote(TimeStampedModel):
    title = models.CharField(max_length=200)
    notes = models.TextField()

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "CAB note"
        verbose_name_plural = "CAB notes"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:cab-detail", kwargs={"pk": self.pk})


class LoginCredential(TimeStampedModel):
    system_name = models.CharField(max_length=200)
    username = models.CharField(max_length=200)
    password_signed = models.TextField()
    url = models.URLField(blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["system_name"]
        verbose_name = "Login credential"
        verbose_name_plural = "Login credentials"

    def __str__(self):
        return self.system_name

    def get_absolute_url(self):
        return reverse("core:credential-list")

    def set_secret(self, raw_password):
        from django.core import signing

        self.password_signed = signing.dumps(raw_password, salt="workhub-login-credentials")

    def get_secret(self):
        from django.core import signing

        try:
            return signing.loads(self.password_signed, salt="workhub-login-credentials")
        except signing.BadSignature:
            return ""
