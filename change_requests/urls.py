from django.urls import path

from change_requests import views

app_name = "change_requests"

urlpatterns = [
    path("", views.CRListView.as_view(), name="list"),
    path("new/", views.CRCreateView.as_view(), name="create"),
    path("milestone/<int:project_id>/new/", views.MilestoneCRCreateView.as_view(), name="milestone-create"),
    path("<int:pk>/", views.CRDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.CRUpdateView.as_view(), name="update"),
    path("<int:pk>/archive/", views.CRArchiveView.as_view(), name="archive"),
    path("<int:pk>/unarchive/", views.CRUnarchiveView.as_view(), name="unarchive"),
    path("<int:pk>/delete/", views.CRDeleteView.as_view(), name="delete"),
]
