from django.urls import path

from apps.auditlog.views import AuditEventsView

urlpatterns = [
    path("events/", AuditEventsView.as_view(), name="audit-events"),
]
