from django.contrib import admin

from core.models import PackageEntry, Tag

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
