from django.contrib import admin

from tickets.models import Ticket


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("ticket_number", "title", "status", "is_archived", "updated_at")
    list_filter = ("status", "is_archived")
    search_fields = ("ticket_number", "title", "findings")
    ordering = ("-updated_at",)
