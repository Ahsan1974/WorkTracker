from django.test import TestCase, override_settings
from django.urls import reverse

from change_requests.models import ChangeRequest
from core.models import LoginCredential
from knowledge.models import Command
from projects.models import Project
from tickets.models import Ticket


class AccessTests(TestCase):
    def test_dashboard_open_without_login(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)


class WorkflowTests(TestCase):
    def test_project_and_milestone_cr(self):
        response = self.client.post(
            reverse("projects:create"),
            {"name": "Core", "code": "prj-1", "status": "active", "notes": "Main"},
        )
        self.assertEqual(response.status_code, 302)
        project = Project.objects.get(code="PRJ-1")
        response = self.client.post(
            reverse("change_requests:milestone-create", args=[project.pk]),
            {"cr_number": "cr-100", "title": "Milestone one", "status": "open", "logic_number": "L-9"},
        )
        self.assertEqual(response.status_code, 302)
        cr = ChangeRequest.objects.get(cr_number="CR-100")
        self.assertEqual(cr.project_id, project.pk)
        list_response = self.client.get(reverse("change_requests:list"))
        self.assertNotContains(list_response, "CR-100")
        detail = self.client.get(project.get_absolute_url())
        self.assertContains(detail, "CR-100")

    def test_standalone_cr_not_linked(self):
        response = self.client.post(
            reverse("change_requests:create"),
            {
                "cr_number": "cr-221",
                "title": "Timeout change",
                "status": "open",
                "procedure": "PAY_UPD",
                "tables_changed": "PAYMENTS",
                "important_queries": "SELECT 1 FROM dual",
            },
        )
        self.assertEqual(response.status_code, 302)
        cr = ChangeRequest.objects.get(cr_number="CR-221")
        self.assertIsNone(cr.project_id)
        self.assertContains(self.client.get(reverse("change_requests:list")), "CR-221")

    def test_ticket_findings(self):
        response = self.client.post(
            reverse("tickets:create"),
            {
                "ticket_number": "inc-1024",
                "title": "API Timeout",
                "status": "open",
                "findings": "Timeout after 30s on UAT.",
            },
        )
        self.assertEqual(response.status_code, 302)
        ticket = Ticket.objects.get(ticket_number="INC-1024")
        self.assertIn("Timeout", ticket.findings)
        self.assertContains(self.client.get(reverse("tickets:list"), {"q": "INC-1024"}), "API Timeout")

    def test_duplicate_ticket_number(self):
        Ticket.objects.create(ticket_number="BUG-1", title="One")
        response = self.client.post(
            reverse("tickets:create"),
            {"ticket_number": "BUG-1", "title": "Two", "status": "open"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Ticket.objects.filter(ticket_number="BUG-1").count(), 1)

    def test_archive_hides_from_list(self):
        ticket = Ticket.objects.create(ticket_number="INC-9", title="Hidden")
        self.client.post(reverse("tickets:archive", args=[ticket.pk]))
        ticket.refresh_from_db()
        self.assertTrue(ticket.is_archived)
        self.assertIsNotNone(ticket.archived_at)
        self.client.get(reverse("tickets:list"))
        response = self.client.get(reverse("tickets:list"))
        self.assertContains(response, "No tickets yet")
        self.assertContains(self.client.get(reverse("core:archive")), "INC-9")

    def test_package_add_remove(self):
        ticket = Ticket.objects.create(ticket_number="TKT-1", title="Pkg")
        self.client.post(
            reverse("core:package-add"),
            {"number": "PKG-44", "kind": "ticket", "pk": ticket.pk, "next": ticket.get_absolute_url()},
        )
        self.assertEqual(ticket.packages.count(), 1)
        pkg = ticket.packages.first()
        self.client.post(
            reverse("core:package-delete", args=[pkg.pk]),
            {"next": ticket.get_absolute_url()},
        )
        self.assertEqual(ticket.packages.count(), 0)

    def test_global_search(self):
        Ticket.objects.create(ticket_number="INC-1044", title="API Timeout", findings="timeout")
        Command.objects.create(title="Check timeout", command="SELECT 1", category="sql")
        response = self.client.get(reverse("dashboard:search"), {"q": "timeout"})
        self.assertContains(response, "INC-1044")
        self.assertContains(response, "Check timeout")

    def test_command_categories_only_sql_and_cmd(self):
        labels = [label for _, label in Command.Category.choices]
        self.assertEqual(labels, ["SQL", "Command Prompt"])

    def test_dashboard_greeting_and_title(self):
        response = self.client.get("/")
        self.assertContains(response, "Hi Ahsan")
        self.assertContains(response, "<title>workhub</title>", html=False)
        self.assertContains(response, "CAB notes")
        self.assertContains(response, "Upcoming alerts")
        self.assertContains(response, "Work this month")
        self.assertContains(response, "Done this month")

    def test_cab_note_create(self):
        response = self.client.post(
            reverse("core:cab-create"),
            {"title": "Friday CAB", "notes": "Approved CR-221 with rollback plan."},
        )
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(reverse("core:cab-list")), "Friday CAB")

    def test_alert_create_and_upcoming_json(self):
        from django.utils import timezone
        from datetime import timedelta

        when = timezone.now() + timedelta(hours=2)
        response = self.client.post(
            reverse("core:alert-create"),
            {
                "title": "Standup",
                "remind_at": when.strftime("%Y-%m-%dT%H:%M"),
                "notify_minutes_before": 15,
                "notes": "Daily",
            },
        )
        self.assertEqual(response.status_code, 302)
        payload = self.client.get(reverse("core:alert-upcoming")).json()
        self.assertEqual(payload["reminders"][0]["title"], "Standup")

    def test_credentials_locked_without_vault(self):
        response = self.client.get(reverse("core:credential-list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/credentials/unlock/", response.url)

    @override_settings(CREDENTIALS_VAULT_PASSWORD="test-vault")
    def test_credentials_unlock_and_save(self):
        wrong = self.client.post(reverse("core:credential-unlock"), {"password": "nope"})
        self.assertEqual(wrong.status_code, 200)
        self.assertContains(wrong, "Wrong password")
        unlocked = self.client.post(reverse("core:credential-unlock"), {"password": "test-vault"})
        self.assertEqual(unlocked.status_code, 302)
        created = self.client.post(
            reverse("core:credential-create"),
            {"system_name": "Office VPN", "username": "ahsan", "password": "office-secret"},
        )
        self.assertEqual(created.status_code, 302)
        item = LoginCredential.objects.get(system_name="Office VPN")
        self.assertEqual(item.username, "ahsan")
        self.assertEqual(item.get_secret(), "office-secret")
        listing = self.client.get(reverse("core:credential-list"))
        self.assertContains(listing, "Office VPN")
        self.assertContains(listing, "ahsan")

    @override_settings(CREDENTIALS_VAULT_PASSWORD="test-vault")
    def test_credentials_ask_password_on_each_visit(self):
        self.client.post(reverse("core:credential-unlock"), {"password": "test-vault"})
        self.assertEqual(self.client.get(reverse("core:credential-list")).status_code, 200)
        self.client.get("/")
        again = self.client.get(reverse("core:credential-list"))
        self.assertEqual(again.status_code, 302)
        self.assertIn("/credentials/unlock/", again.url)

    def test_cr_multiple_logic_procedure_tables(self):
        response = self.client.post(
            reverse("change_requests:create"),
            {
                "cr_number": "cr-330",
                "title": "Multi logic",
                "status": "open",
                "logic_items": ["L-1", "L-2"],
                "procedure_items": ["PAY_UPD", "PAY_INS"],
                "table_items": ["PAYMENTS", "AUDIT_LOG"],
            },
        )
        self.assertEqual(response.status_code, 302)
        cr = ChangeRequest.objects.get(cr_number="CR-330")
        self.assertEqual(cr.logic_list, ["L-1", "L-2"])
        self.assertEqual(cr.procedure_list, ["PAY_UPD", "PAY_INS"])
        self.assertEqual(cr.tables_list, ["PAYMENTS", "AUDIT_LOG"])
        detail = self.client.get(cr.get_absolute_url())
        self.assertContains(detail, "L-2")
        self.assertContains(detail, "PAY_INS")
        self.assertContains(detail, "AUDIT_LOG")
