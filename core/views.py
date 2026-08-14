from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from change_requests.models import ChangeRequest
from core.models import PackageEntry
from knowledge.models import Command
from projects.models import Project
from tickets.models import Ticket


def handler403(request, exception=None):
    return render(request, "errors/403.html", status=403)


def handler404(request, exception=None):
    return render(request, "errors/404.html", status=404)


def handler500(request):
    return render(request, "errors/500.html", status=500)


def archive(request):
    context = {
        "projects": Project.objects.filter(is_archived=True)[:50],
        "tickets": Ticket.objects.filter(is_archived=True)[:50],
        "change_requests": ChangeRequest.objects.filter(is_archived=True)[:50],
        "commands": Command.objects.filter(is_archived=True)[:50],
    }
    return render(request, "core/archive.html", context)


class PackageAddView(View):
    def post(self, request):
        number = (request.POST.get("number") or "").strip()
        kind = request.POST.get("kind")
        pk = request.POST.get("pk")
        next_url = request.POST.get("next") or "/"
        if not number:
            messages.error(request, "Enter a package number.")
            return redirect(next_url)
        entry = PackageEntry(number=number)
        try:
            if kind == "project":
                entry.project = get_object_or_404(Project, pk=pk)
            elif kind == "cr":
                entry.change_request = get_object_or_404(ChangeRequest, pk=pk)
            elif kind == "ticket":
                entry.ticket = get_object_or_404(Ticket, pk=pk)
            else:
                messages.error(request, "Unknown record type.")
                return redirect(next_url)
        except ValueError:
            messages.error(request, "Invalid record.")
            return redirect(next_url)
        entry.save()
        messages.success(request, f"Package {number} added.")
        return redirect(next_url)


class PackageDeleteView(View):
    def post(self, request, pk):
        entry = get_object_or_404(PackageEntry, pk=pk)
        next_url = request.POST.get("next") or "/"
        number = entry.number
        entry.delete()
        messages.success(request, f"Package {number} removed.")
        return redirect(next_url)
