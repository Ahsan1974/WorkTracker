from django.contrib import admin

from tasks.models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "due_date", "updated_at")
    list_filter = ("status",)
    search_fields = ("title", "description")
    ordering = ("due_date", "-updated_at")
