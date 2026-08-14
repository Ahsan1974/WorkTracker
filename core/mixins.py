from django import forms
from django.conf import settings
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views import View

from activity.utils import log_activity, record_view


class LoginRequired:
    """Local personal app — authentication is disabled."""


class BootstrapFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            css = widget.attrs.get("class", "")
            if isinstance(widget, forms.Select):
                widget.attrs["class"] = f"{css} form-select".strip()
            elif isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = f"{css} form-check-input".strip()
            elif isinstance(widget, forms.FileInput):
                widget.attrs["class"] = f"{css} form-control".strip()
            elif isinstance(widget, forms.Textarea):
                widget.attrs["class"] = f"{css} form-control".strip()
                widget.attrs.setdefault("rows", 4)
            else:
                widget.attrs["class"] = f"{css} form-control".strip()


class PaginationMixin:
    paginate_by = 20

    def get_paginate_by(self, queryset):
        per_page = self.request.GET.get("per_page", "20")
        if per_page in {"20", "50", "100"}:
            return int(per_page)
        return 20

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["per_page"] = str(self.get_paginate_by(None))
        query = self.request.GET.copy()
        query.pop("page", None)
        context["querystring"] = query.urlencode()
        return context


class SearchFilterMixin:
    search_fields = []
    filter_fields = []
    sort_map = {
        "updated": "-updated_at",
        "created": "-created_at",
        "priority": "priority",
        "title": "title",
    }
    default_sort = "updated"

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q and self.search_fields:
            query = Q()
            for field in self.search_fields:
                query |= Q(**{f"{field}__icontains": q})
            qs = qs.filter(query).distinct()
        for field in self.filter_fields:
            value = self.request.GET.get(field, "").strip()
            if value:
                qs = qs.filter(**{field: value})
        date_from = self.request.GET.get("date_from", "").strip()
        date_to = self.request.GET.get("date_to", "").strip()
        date_field = getattr(self, "date_filter_field", None)
        if date_field and date_from:
            qs = qs.filter(**{f"{date_field}__gte": date_from})
        if date_field and date_to:
            qs = qs.filter(**{f"{date_field}__lte": date_to})
        sort = self.request.GET.get("sort", self.default_sort)
        order = self.sort_map.get(sort, self.sort_map.get(self.default_sort, "-updated_at"))
        return qs.order_by(order)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["current_filters"] = {
            key: self.request.GET.get(key, "")
            for key in ["q", "sort", *self.filter_fields, "date_from", "date_to", "due_from", "due_to"]
        }
        has_filters = any(self.request.GET.get(k) for k in context["current_filters"] if k != "sort")
        context["has_filters"] = has_filters
        return context


class ActiveOnlyMixin:
    def get_queryset(self):
        qs = super().get_queryset()
        if hasattr(qs.model, "is_archived"):
            qs = qs.filter(is_archived=False)
        return qs


class ViewTrackingMixin:
    entity_type = ""

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        record_view(
            entity_type=self.entity_type or obj._meta.model_name,
            entity_id=obj.pk,
            title=str(obj),
            url=obj.get_absolute_url(),
        )
        return obj


class SuccessMessageMixin:
    success_message = "Saved successfully."

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, self.success_message)
        return response


class ArchiveView(LoginRequired, View):
    model = None
    entity_type = ""
    success_url_name = ""

    def post(self, request, pk):
        obj = get_object_or_404(self.model, pk=pk)
        obj.is_archived = True
        obj.archived_at = timezone.now()
        obj.save(update_fields=["is_archived", "archived_at", "updated_at"])
        log_activity("archived", self.entity_type, obj.pk, f"Archived {obj}")
        messages.success(request, f"{obj} archived.")
        return redirect(self.success_url_name)


class UnarchiveView(LoginRequired, View):
    model = None
    entity_type = ""
    success_url_name = ""

    def post(self, request, pk):
        obj = get_object_or_404(self.model, pk=pk)
        obj.is_archived = False
        obj.archived_at = None
        obj.save(update_fields=["is_archived", "archived_at", "updated_at"])
        log_activity("unarchived", self.entity_type, obj.pk, f"Restored {obj}")
        messages.success(request, f"{obj} restored from archive.")
        return redirect(obj.get_absolute_url())


class FavoriteToggleView(LoginRequired, View):
    model = None

    def post(self, request, pk):
        obj = get_object_or_404(self.model, pk=pk)
        obj.is_favorite = not obj.is_favorite
        obj.save(update_fields=["is_favorite", "updated_at"])
        state = "added to favorites" if obj.is_favorite else "removed from favorites"
        messages.success(request, f"{obj} {state}.")
        next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or obj.get_absolute_url()
        return redirect(next_url)


def validate_upload(uploaded_file):
    """Return an error string if the file is invalid, else None."""
    if not uploaded_file:
        return None
    if uploaded_file.size > settings.MAX_UPLOAD_SIZE_BYTES:
        return f"File exceeds the {settings.MAX_UPLOAD_SIZE_MB} MB upload limit."
    name = uploaded_file.name.lower()
    ext = "." + name.rsplit(".", 1)[-1] if "." in name else ""
    if ext not in settings.ALLOWED_UPLOAD_EXTENSIONS:
        allowed = ", ".join(sorted(settings.ALLOWED_UPLOAD_EXTENSIONS))
        return f"File type not allowed. Supported: {allowed}"
    return None
