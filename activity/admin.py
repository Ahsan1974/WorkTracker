from django.contrib import admin

from activity.models import Activity, RecentView


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "action", "entity_type", "description")
    list_filter = ("action", "entity_type")
    search_fields = ("description",)
    ordering = ("-timestamp",)
    readonly_fields = ("action", "entity_type", "entity_id", "description", "timestamp")


@admin.register(RecentView)
class RecentViewAdmin(admin.ModelAdmin):
    list_display = ("title", "entity_type", "viewed_at")
    search_fields = ("title",)
