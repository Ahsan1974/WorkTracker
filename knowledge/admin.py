from django.contrib import admin

from knowledge.models import Command, Link, Note, Resource


@admin.register(Command)
class CommandAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_archived", "updated_at")
    list_filter = ("category", "is_archived")
    search_fields = ("title", "command", "description")
    ordering = ("-updated_at",)


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "resource_type", "category", "updated_at")
    search_fields = ("title", "description")


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ("title", "is_archived", "updated_at")
    search_fields = ("title", "content")


@admin.register(Link)
class LinkAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "updated_at")
    search_fields = ("title", "url")
