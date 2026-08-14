from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from activity.utils import log_activity
from core.mixins import (
    ActiveOnlyMixin,
    ArchiveView,
    LoginRequired,
    PaginationMixin,
    SearchFilterMixin,
    UnarchiveView,
    ViewTrackingMixin,
)
from core.views_mixins import CsvExportMixin, WorkHubFormMixin
from tickets.forms import TicketForm
from tickets.models import Ticket


class TicketListView(
    LoginRequired, ActiveOnlyMixin, SearchFilterMixin, PaginationMixin, CsvExportMixin, ListView
):
    model = Ticket
    template_name = "tickets/list.html"
    context_object_name = "tickets"
    search_fields = ["ticket_number", "title", "findings"]
    filter_fields = ["status"]
    sort_map = {
        "updated": "-updated_at",
        "created": "-created_at",
        "title": "title",
        "number": "ticket_number",
    }
    csv_filename = "tickets.csv"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_choices"] = Ticket.Status.choices
        return context

    def get_csv_headers(self):
        return ["Ticket", "Title", "Status", "Updated"]

    def get_csv_row(self, obj):
        return [obj.ticket_number, obj.title, obj.status, obj.updated_at]


class TicketDetailView(LoginRequired, ViewTrackingMixin, DetailView):
    model = Ticket
    template_name = "tickets/detail.html"
    context_object_name = "ticket"
    entity_type = "ticket"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["packages"] = self.object.packages.all()
        return context


class TicketCreateView(LoginRequired, WorkHubFormMixin, CreateView):
    model = Ticket
    form_class = TicketForm
    template_name = "tickets/form.html"
    entity_type = "ticket"
    activity_action = "created"
    success_message = "Ticket saved."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "New Ticket"
        return context


class TicketUpdateView(LoginRequired, WorkHubFormMixin, UpdateView):
    model = Ticket
    form_class = TicketForm
    template_name = "tickets/form.html"
    entity_type = "ticket"
    activity_action = "updated"
    success_message = "Ticket updated."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Edit {self.object.ticket_number}"
        return context


class TicketDeleteView(LoginRequired, DeleteView):
    model = Ticket
    template_name = "includes/confirm_delete.html"
    success_url = reverse_lazy("tickets:list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "object_label": str(self.object),
                "warning": "This action cannot be undone.",
                "cancel_url": self.object.get_absolute_url(),
            }
        )
        return context

    def form_valid(self, form):
        log_activity("deleted", "ticket", self.object.pk, f"Deleted {self.object}")
        messages.success(self.request, "Ticket permanently deleted.")
        return super().form_valid(form)


class TicketArchiveView(ArchiveView):
    model = Ticket
    entity_type = "ticket"
    success_url_name = "tickets:list"


class TicketUnarchiveView(UnarchiveView):
    model = Ticket
    entity_type = "ticket"
    success_url_name = "tickets:list"
