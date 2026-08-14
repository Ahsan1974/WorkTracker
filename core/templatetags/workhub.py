from django import template
from django.template.defaultfilters import filesizeformat
from django.utils.safestring import mark_safe
from django.utils.timezone import localtime
import markdown

register = template.Library()

PRIORITY_CLASS = {
    "critical": "badge-critical",
    "high": "badge-high",
    "medium": "badge-medium",
    "low": "badge-low",
}

STATUS_CLASS = {
    "open": "badge-open",
    "in_progress": "badge-progress",
    "blocked": "badge-blocked",
    "waiting": "badge-waiting",
    "testing": "badge-testing",
    "resolved": "badge-resolved",
    "closed": "badge-closed",
    "planning": "badge-waiting",
    "active": "badge-open",
    "on_hold": "badge-waiting",
    "completed": "badge-resolved",
    "archived": "badge-closed",
    "draft": "badge-waiting",
    "pending_approval": "badge-high",
    "approved": "badge-open",
    "development": "badge-progress",
    "ready_for_deployment": "badge-testing",
    "deployed": "badge-resolved",
    "rejected": "badge-blocked",
    "todo": "badge-waiting",
    "done": "badge-resolved",
    "cancelled": "badge-closed",
}


@register.simple_tag
def query_replace(querystring, **kwargs):
    from django.http import QueryDict

    query = QueryDict(querystring, mutable=True)
    for key, value in kwargs.items():
        if value is None or value == "":
            query.pop(key, None)
        else:
            query[key] = value
    return query.urlencode()


@register.filter
def badge_priority(value):
    css = PRIORITY_CLASS.get(value, "badge-medium")
    label = (value or "").replace("_", " ").title()
    return mark_safe(f'<span class="wh-badge {css}">{label}</span>')


@register.filter
def badge_status(value):
    css = STATUS_CLASS.get(value, "badge-waiting")
    label = (value or "").replace("_", " ").title()
    if value == "pending_approval":
        label = "Pending Approval"
    if value == "ready_for_deployment":
        label = "Ready for Deployment"
    if value == "in_progress":
        label = "In Progress"
    if value == "on_hold":
        label = "On Hold"
    return mark_safe(f'<span class="wh-badge {css}">{label}</span>')


@register.filter
def render_markdown(text):
    html = markdown.markdown(
        text or "",
        extensions=["fenced_code", "tables", "nl2br"],
    )
    return mark_safe(html)


@register.filter
def human_size(value):
    if value is None:
        return "—"
    return filesizeformat(value)


@register.filter
def relative_when(value):
    if not value:
        return ""
    from django.utils import timezone
    from datetime import timedelta

    now = timezone.now()
    value = localtime(value) if timezone.is_aware(value) else value
    delta = now - value
    if delta < timedelta(minutes=1):
        return "Just now"
    if delta < timedelta(hours=1):
        minutes = max(1, int(delta.total_seconds() // 60))
        return f"{minutes} min ago"
    if delta.days == 0:
        return value.strftime("%I:%M %p").lstrip("0")
    if delta.days == 1:
        return "Yesterday"
    if delta.days < 7:
        return f"{delta.days} days ago"
    return value.strftime("%b %d")


@register.filter
def split_csv(value):
    if not value:
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


@register.filter
def get_item(mapping, key):
    if not mapping:
        return 0
    return mapping.get(key, 0)


@register.filter
def bar_height(count):
    try:
        count = int(count or 0)
    except (TypeError, ValueError):
        count = 0
    return min(72, max(4, count * 8 + 4))
