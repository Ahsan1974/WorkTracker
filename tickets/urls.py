from django.urls import path

from tickets import views

app_name = "tickets"

urlpatterns = [
    path("", views.TicketListView.as_view(), name="list"),
    path("new/", views.TicketCreateView.as_view(), name="create"),
    path("<int:pk>/", views.TicketDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.TicketUpdateView.as_view(), name="update"),
    path("<int:pk>/archive/", views.TicketArchiveView.as_view(), name="archive"),
    path("<int:pk>/unarchive/", views.TicketUnarchiveView.as_view(), name="unarchive"),
    path("<int:pk>/delete/", views.TicketDeleteView.as_view(), name="delete"),
]
