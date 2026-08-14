from django.urls import path

from core import views

app_name = "core"

urlpatterns = [
    path("archive/", views.archive, name="archive"),
    path("packages/add/", views.PackageAddView.as_view(), name="package-add"),
    path("packages/<int:pk>/delete/", views.PackageDeleteView.as_view(), name="package-delete"),
    path("alerts/", views.ReminderListView.as_view(), name="alert-list"),
    path("alerts/new/", views.ReminderCreateView.as_view(), name="alert-create"),
    path("alerts/upcoming.json", views.upcoming_alerts_json, name="alert-upcoming"),
    path("alerts/<int:pk>/edit/", views.ReminderUpdateView.as_view(), name="alert-update"),
    path("alerts/<int:pk>/done/", views.ReminderCompleteView.as_view(), name="alert-complete"),
    path("alerts/<int:pk>/notified/", views.ReminderNotifiedView.as_view(), name="alert-notified"),
    path("alerts/<int:pk>/delete/", views.ReminderDeleteView.as_view(), name="alert-delete"),
    path("cab/", views.CabNoteListView.as_view(), name="cab-list"),
    path("cab/new/", views.CabNoteCreateView.as_view(), name="cab-create"),
    path("cab/<int:pk>/", views.CabNoteDetailView.as_view(), name="cab-detail"),
    path("cab/<int:pk>/edit/", views.CabNoteUpdateView.as_view(), name="cab-update"),
    path("cab/<int:pk>/delete/", views.CabNoteDeleteView.as_view(), name="cab-delete"),
    path("credentials/unlock/", views.CredentialUnlockView.as_view(), name="credential-unlock"),
    path("credentials/lock/", views.CredentialLockView.as_view(), name="credential-lock"),
    path("credentials/", views.CredentialListView.as_view(), name="credential-list"),
    path("credentials/new/", views.CredentialCreateView.as_view(), name="credential-create"),
    path("credentials/<int:pk>/edit/", views.CredentialUpdateView.as_view(), name="credential-update"),
    path("credentials/<int:pk>/delete/", views.CredentialDeleteView.as_view(), name="credential-delete"),
]
