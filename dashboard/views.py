import io
import zipfile
from calendar import monthrange
from datetime import date, timedelta
from pathlib import Path
from shutil import copy2
from tempfile import NamedTemporaryFile

from django.conf import settings
from django.db.models import Count, Q
from django.http import FileResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.generic import TemplateView

from activity.models import Activity, RecentView
from change_requests.models import ChangeRequest
from core.models import CabNote, Reminder
from knowledge.models import Command
from projects.models import Project
from tasks.models import Task
from tickets.models import Ticket


class DashboardView(TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.localtime()

        tickets = Ticket.objects.filter(is_archived=False)
        standalone_crs = ChangeRequest.objects.filter(is_archived=False, project__isnull=True)
        milestone_crs = ChangeRequest.objects.filter(is_archived=False, project__isnull=False)
        projects = Project.objects.filter(is_archived=False)
        open_ticket_statuses = [Ticket.Status.OPEN, Ticket.Status.IN_PROGRESS]
        open_cr_statuses = [
            ChangeRequest.Status.OPEN,
            ChangeRequest.Status.IN_PROGRESS,
            ChangeRequest.Status.TESTING,
        ]
        today = timezone.localdate()
        month_start = today.replace(day=1)
        days_in_month = monthrange(today.year, today.month)[1]

        ticket_status = {row["status"]: row["n"] for row in tickets.values("status").annotate(n=Count("id"))}
        trend_labels = []
        trend_tickets = []
        trend_crs = []
        trend_tasks = []
        for day_num in range(1, days_in_month + 1):
            day = today.replace(day=day_num)
            trend_labels.append(str(day_num))
            if day > today:
                trend_tickets.append(0)
                trend_crs.append(0)
                trend_tasks.append(0)
                continue
            trend_tickets.append(tickets.filter(created_at__date=day).count())
            trend_crs.append(standalone_crs.filter(created_at__date=day).count())
            trend_tasks.append(Task.objects.filter(created_at__date=day).count())

        resolved_tickets = tickets.filter(status__in=[Ticket.Status.RESOLVED, Ticket.Status.CLOSED]).count()
        open_ticket_count = tickets.filter(status__in=open_ticket_statuses).count()
        total_tickets = tickets.count() or 1
        done_this_month = Task.objects.filter(status=Task.Status.DONE, updated_at__date__gte=month_start).count()

        context.update(
            {
                "greeting": "Hi Ahsan",
                "stats": {
                    "active_projects": projects.exclude(status=Project.Status.COMPLETED).count(),
                    "open_tickets": open_ticket_count,
                    "open_crs": standalone_crs.filter(status__in=open_cr_statuses).count(),
                    "milestone_crs": milestone_crs.count(),
                    "tasks_due_soon": Task.objects.open()
                    .filter(due_date__isnull=False, due_date__lte=today + timedelta(days=3))
                    .count(),
                    "overdue_tasks": Task.objects.overdue().count(),
                    "commands": Command.objects.filter(is_archived=False).count(),
                    "alerts": Reminder.objects.filter(is_done=False, remind_at__gte=now).count(),
                    "cab_notes": CabNote.objects.count(),
                    "done_this_month": done_this_month,
                    "ticket_close_rate": round(100 * resolved_tickets / total_tickets),
                },
                "chart_data": {
                    "trend_labels": trend_labels,
                    "trend_tickets": trend_tickets,
                    "trend_crs": trend_crs,
                    "trend_tasks": trend_tasks,
                    "ticket_labels": ["Open", "In progress", "Resolved", "Closed"],
                    "ticket_values": [
                        ticket_status.get(Ticket.Status.OPEN, 0),
                        ticket_status.get(Ticket.Status.IN_PROGRESS, 0),
                        ticket_status.get(Ticket.Status.RESOLVED, 0),
                        ticket_status.get(Ticket.Status.CLOSED, 0),
                    ],
                    "task_labels": ["Overdue", "Today", "Upcoming", "Done this month"],
                    "task_values": [
                        Task.objects.overdue().count(),
                        Task.objects.due_today().count(),
                        Task.objects.upcoming().count(),
                        done_this_month,
                    ],
                },
                "open_tickets": tickets.filter(status__in=open_ticket_statuses).order_by("-updated_at")[:8],
                "open_crs": standalone_crs.filter(status__in=open_cr_statuses).order_by("-updated_at")[:8],
                "tasks_today": Task.objects.due_today()[:6],
                "overdue_tasks": Task.objects.overdue()[:6],
                "upcoming_tasks": Task.objects.upcoming()[:6],
                "recent_projects": projects.order_by("-updated_at")[:6],
                "upcoming_alerts": Reminder.objects.filter(is_done=False, remind_at__gte=now).order_by("remind_at")[:5],
                "recent_cab": CabNote.objects.all()[:4],
                "activity_items": Activity.objects.all()[:10],
                "recent_views": RecentView.objects.all()[:8],
            }
        )
        return context


def global_search(request):
    q = request.GET.get("q", "").strip()
    results = {}
    total = 0
    if q:
        results["projects"] = Project.objects.filter(
            Q(name__icontains=q) | Q(code__icontains=q) | Q(notes__icontains=q)
        ).distinct()[:12]
        results["tickets"] = Ticket.objects.filter(
            Q(ticket_number__icontains=q) | Q(title__icontains=q) | Q(findings__icontains=q)
        ).distinct()[:12]
        results["change_requests"] = ChangeRequest.objects.filter(
            Q(cr_number__icontains=q)
            | Q(title__icontains=q)
            | Q(logic_number__icontains=q)
            | Q(procedure__icontains=q)
            | Q(important_queries__icontains=q)
            | Q(notes__icontains=q)
        ).distinct()[:12]
        results["commands"] = Command.objects.filter(
            Q(title__icontains=q) | Q(command__icontains=q) | Q(description__icontains=q)
        ).distinct()[:12]
        results["tasks"] = Task.objects.filter(Q(title__icontains=q) | Q(description__icontains=q)).distinct()[:12]
        results["alerts"] = Reminder.objects.filter(Q(title__icontains=q) | Q(notes__icontains=q)).distinct()[:12]
        results["cab"] = CabNote.objects.filter(Q(title__icontains=q) | Q(notes__icontains=q)).distinct()[:12]
        total = sum(len(v) for v in results.values())
    return render(request, "dashboard/search.html", {"q": q, "results": results, "total": total})


def settings_page(request):
    return render(
        request,
        "dashboard/settings.html",
        {
            "debug": settings.DEBUG,
            "time_zone": settings.TIME_ZONE,
            "db_engine": settings.DATABASES["default"].get("ENGINE", ""),
        },
    )


def backup_page(request):
    db_path = Path(settings.BASE_DIR) / "db.sqlite3"
    return render(
        request,
        "dashboard/backup.html",
        {
            "db_exists": db_path.exists(),
            "db_size": db_path.stat().st_size if db_path.exists() else 0,
            "is_sqlite": "sqlite" in settings.DATABASES["default"].get("ENGINE", ""),
        },
    )


def backup_download(request):
    buffer = io.BytesIO()
    db_path = Path(settings.BASE_DIR) / "db.sqlite3"
    media_root = Path(settings.MEDIA_ROOT)
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        if db_path.exists():
            with NamedTemporaryFile(delete=False, suffix=".sqlite3") as tmp:
                tmp_path = Path(tmp.name)
            try:
                copy2(db_path, tmp_path)
                archive.write(tmp_path, "db.sqlite3")
            finally:
                tmp_path.unlink(missing_ok=True)
        if media_root.exists():
            for path in media_root.rglob("*"):
                if path.is_file():
                    archive.write(path, f"media/{path.relative_to(media_root).as_posix()}")
        archive.writestr(
            "BACKUP.txt",
            (
                f"WorkHub backup created {date.today().isoformat()}\n"
                "Restore: stop the server, replace db.sqlite3, extract media/ if needed.\n"
            ),
        )
    buffer.seek(0)
    filename = f"workhub-backup-{date.today().isoformat()}.zip"
    return FileResponse(buffer, as_attachment=True, filename=filename)
