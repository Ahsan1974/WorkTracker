def workhub(request):
    from activity.models import RecentView
    from knowledge.models import Command
    from tasks.models import Task

    return {
        "recent_views": RecentView.objects.all()[:8],
        "sidebar_command_count": Command.objects.filter(is_archived=False).count(),
        "sidebar_overdue_tasks": Task.objects.overdue().count(),
    }
