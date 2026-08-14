from django.contrib import admin

from change_requests.models import ChangeRequest


@admin.register(ChangeRequest)
class ChangeRequestAdmin(admin.ModelAdmin):
    list_display = ("cr_number", "title", "project", "status", "is_archived", "updated_at")
    list_filter = ("status", "is_archived")
    search_fields = ("cr_number", "title", "logic_number", "procedure", "notes")
    ordering = ("-updated_at",)
