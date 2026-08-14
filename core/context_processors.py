from django.utils import timezone

from activity.models import RecentView
from core.models import Reminder
from knowledge.models import Command
from tasks.models import Task


def workhub(request):
    now = timezone.now()
    return {
        "recent_views": RecentView.objects.all()[:8],
        "sidebar_command_count": Command.objects.filter(is_archived=False).count(),
        "sidebar_overdue_tasks": Task.objects.overdue().count(),
        "upcoming_alert_count": Reminder.objects.filter(is_done=False, remind_at__gte=now).count(),
        "next_alerts": Reminder.objects.filter(is_done=False, remind_at__gte=now).order_by("remind_at")[:4],
    }
