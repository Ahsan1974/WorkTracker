from django.contrib import admin

from core.models import CabNote, PackageEntry, Reminder, Tag

admin.site.site_header = "WorkHub Admin"
admin.site.site_title = "WorkHub"
admin.site.index_title = "Backup administration"


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    search_fields = ("name", "slug")
    ordering = ("name",)


@admin.register(PackageEntry)
class PackageEntryAdmin(admin.ModelAdmin):
    list_display = ("number", "project", "change_request", "ticket", "created_at")
    search_fields = ("number",)


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ("title", "remind_at", "notify_minutes_before", "is_done", "created_at")
    list_filter = ("is_done",)
    search_fields = ("title", "notes")


@admin.register(CabNote)
class CabNoteAdmin(admin.ModelAdmin):
    list_display = ("title", "updated_at", "created_at")
    search_fields = ("title", "notes")
