from django.urls import path

from core import views

app_name = "core"

urlpatterns = [
    path("archive/", views.archive, name="archive"),
    path("packages/add/", views.PackageAddView.as_view(), name="package-add"),
    path("packages/<int:pk>/delete/", views.PackageDeleteView.as_view(), name="package-delete"),
]
