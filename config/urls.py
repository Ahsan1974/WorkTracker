from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("dashboard.urls")),
    path("projects/", include("projects.urls")),
    path("tickets/", include("tickets.urls")),
    path("change-requests/", include("change_requests.urls")),
    path("", include("knowledge.urls")),
    path("tasks/", include("tasks.urls")),
    path("", include("core.urls")),
]

handler403 = "core.views.handler403"
handler404 = "core.views.handler404"
handler500 = "core.views.handler500"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
