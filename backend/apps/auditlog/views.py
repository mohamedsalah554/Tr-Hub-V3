from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.auditlog.models import AuditEvent
from apps.iam.api_permissions import HasIAMPermission


class AuditEventsView(APIView):
    """Permission-gated, read-only access to immutable audit events."""

    permission_classes = [IsAuthenticated, HasIAMPermission]
    required_permission = "auditlog.records.view"

    def get(self, request):
        events = AuditEvent.objects.select_related("actor").all()

        event_code = request.query_params.get("event_code", "").strip()
        actor = request.query_params.get("actor", "").strip()
        target_type = request.query_params.get("target_type", "").strip()
        if event_code:
            events = events.filter(event_code=event_code)
        if actor:
            events = events.filter(actor_username__icontains=actor)
        if target_type:
            events = events.filter(target_type=target_type)

        try:
            page_number = max(1, int(request.query_params.get("page", "1")))
            page_size = min(100, max(1, int(request.query_params.get("page_size", "25"))))
        except (TypeError, ValueError):
            return Response({"detail": "page and page_size must be integers."}, status=400)

        paginator = Paginator(events, page_size)
        try:
            page = paginator.page(page_number)
        except (EmptyPage, PageNotAnInteger):
            page = paginator.page(paginator.num_pages or 1)

        return Response({
            "count": paginator.count,
            "page": page.number,
            "page_size": page_size,
            "results": [
                {
                    "id": event.pk,
                    "event_code": event.event_code,
                    "actor": {
                        "id": event.actor_id,
                        "username": event.actor_username,
                    },
                    "target": {
                        "type": event.target_type,
                        "id": event.target_id,
                    },
                    "occurred_at": event.occurred_at,
                    "ip_address": event.ip_address,
                    "user_agent": event.user_agent,
                    "request_id": event.request_id,
                    "metadata": event.metadata,
                }
                for event in page.object_list
            ],
        })
