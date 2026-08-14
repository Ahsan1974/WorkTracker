from django.contrib import admin

from projects.models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "status", "is_archived", "updated_at")
    list_filter = ("status", "is_archived")
    search_fields = ("name", "code", "notes")
    ordering = ("-updated_at",)
