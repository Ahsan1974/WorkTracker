from django.urls import path

from dashboard import views

app_name = "dashboard"

urlpatterns = [
    path("", views.DashboardView.as_view(), name="home"),
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),
    path("search/", views.global_search, name="search"),
    path("settings/", views.settings_page, name="settings"),
    path("settings/backup/", views.backup_page, name="backup"),
    path("settings/backup/download/", views.backup_download, name="backup-download"),
]
