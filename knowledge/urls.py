from django.urls import path

from knowledge import views

app_name = "knowledge"

urlpatterns = [
    path("commands/", views.CommandListView.as_view(), name="command-list"),
    path("commands/new/", views.CommandCreateView.as_view(), name="command-create"),
    path("commands/<int:pk>/", views.CommandDetailView.as_view(), name="command-detail"),
    path("commands/<int:pk>/edit/", views.CommandUpdateView.as_view(), name="command-update"),
    path("commands/<int:pk>/archive/", views.CommandArchiveView.as_view(), name="command-archive"),
    path("commands/<int:pk>/unarchive/", views.CommandUnarchiveView.as_view(), name="command-unarchive"),
    path("commands/<int:pk>/delete/", views.CommandDeleteView.as_view(), name="command-delete"),
]
