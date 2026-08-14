from pathlib import Path

from django.db import models
from django.urls import reverse
from django.utils.text import get_valid_filename

from core.models import ArchivableModel, TimeStampedModel


def resource_upload_to(instance, filename):
    name = get_valid_filename(filename)
    project = "general"
    if instance.project_id:
        project = get_valid_filename(instance.project.code or str(instance.project_id))
    return f"resources/{project}/{name}"


class Command(ArchivableModel):
    class Category(models.TextChoices):
        SQL = "sql", "SQL"
        CMD = "cmd", "Command Prompt"

    title = models.CharField(max_length=200, db_index=True)
    command = models.TextField()
    description = models.TextField(blank=True)
    category = models.CharField(
        max_length=30,
        choices=Category.choices,
        default=Category.SQL,
        db_index=True,
    )

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("knowledge:command-detail", kwargs={"pk": self.pk})


class Resource(TimeStampedModel):
    class ResourceType(models.TextChoices):
        FILE = "file", "Uploaded File"
        LINK = "link", "External Link"

    class Category(models.TextChoices):
        DOCUMENTATION = "documentation", "Documentation"
        REQUIREMENTS = "requirements", "Requirements"
        DESIGN = "design", "Design"
        DATABASE = "database", "Database"
        DEPLOYMENT = "deployment", "Deployment"
        CONFIGURATION = "configuration", "Configuration"
        API = "api", "API"
        TESTING = "testing", "Testing"
        MEETING_NOTES = "meeting_notes", "Meeting Notes"
        REFERENCE = "reference", "Reference"
        OTHER = "other", "Other"

    title = models.CharField(max_length=200, db_index=True)
    description = models.TextField(blank=True)
    resource_type = models.CharField(
        max_length=10,
        choices=ResourceType.choices,
        default=ResourceType.FILE,
    )
    category = models.CharField(
        max_length=30,
        choices=Category.choices,
        default=Category.OTHER,
        db_index=True,
    )
    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="resources",
    )
    uploaded_file = models.FileField(upload_to=resource_upload_to, blank=True)
    external_url = models.URLField(blank=True)
    version = models.CharField(max_length=50, blank=True)
    is_favorite = models.BooleanField(default=False, db_index=True)
    tags = models.ManyToManyField("core.Tag", blank=True, related_name="resources")

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("knowledge:resource-detail", kwargs={"pk": self.pk})

    def filename(self):
        if self.uploaded_file:
            return Path(self.uploaded_file.name).name
        return ""

    def file_extension(self):
        name = self.filename()
        return Path(name).suffix.lower().lstrip(".") if name else ""

    def filesize(self):
        if self.uploaded_file:
            try:
                return self.uploaded_file.size
            except OSError:
                return None
        return None

    def is_previewable(self):
        return self.file_extension() in {
            "png",
            "jpg",
            "jpeg",
            "gif",
            "webp",
            "txt",
            "md",
            "csv",
            "json",
            "xml",
            "sql",
            "log",
            "pdf",
        }


class Note(ArchivableModel):
    title = models.CharField(max_length=200, db_index=True)
    content = models.TextField(blank=True)
    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="knowledge_notes",
    )
    related_ticket = models.ForeignKey(
        "tickets.Ticket",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="knowledge_notes",
    )
    related_cr = models.ForeignKey(
        "change_requests.ChangeRequest",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="knowledge_notes",
    )
    is_pinned = models.BooleanField(default=False, db_index=True)
    is_favorite = models.BooleanField(default=False, db_index=True)
    tags = models.ManyToManyField("core.Tag", blank=True, related_name="notes")

    class Meta:
        ordering = ["-is_pinned", "-updated_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("knowledge:note-detail", kwargs={"pk": self.pk})


class Link(TimeStampedModel):
    class Category(models.TextChoices):
        JIRA = "jira", "JIRA"
        GITLAB = "gitlab", "GitLab"
        GITHUB = "github", "GitHub"
        CONFLUENCE = "confluence", "Confluence"
        SWAGGER = "swagger", "Swagger"
        PRODUCTION = "production", "Production URL"
        UAT = "uat", "UAT URL"
        DATABASE = "database", "Database Dashboard"
        MONITORING = "monitoring", "Monitoring"
        DOCUMENTATION = "documentation", "Documentation"
        VENDOR = "vendor", "Vendor Documentation"
        OTHER = "other", "Other"

    title = models.CharField(max_length=200, db_index=True)
    url = models.URLField()
    description = models.TextField(blank=True)
    category = models.CharField(
        max_length=30,
        choices=Category.choices,
        default=Category.OTHER,
        db_index=True,
    )
    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="links",
    )
    environment = models.CharField(max_length=100, blank=True)
    is_favorite = models.BooleanField(default=False, db_index=True)
    tags = models.ManyToManyField("core.Tag", blank=True, related_name="links")

    class Meta:
        ordering = ["-is_favorite", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("knowledge:link-detail", kwargs={"pk": self.pk})
