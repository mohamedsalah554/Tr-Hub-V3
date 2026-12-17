from django.db.models import Q
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.auditlog.models import AuditEvent
from apps.iam.api_permissions import HasIAMPermission
from apps.iam.authorization import has_iam_permission


OPERATIONAL_EVENT_PREFIXES = (
    "planning.",
    "training.",
    "surveys.",
    "evaluation.",
    "members.",
    "trainers.",
)


class AuditEventsView(APIView):
    """Permission-gated, read-only access to full or operational audit events."""

    permission_classes = [IsAuthenticated, HasIAMPermission]

    def get_required_permission(self, request):
        if has_iam_permission(request.user, "auditlog.records.view"):
            return "auditlog.records.view"
        return "auditlog.operational_events.view"

    def get(self, request):
        has_full_audit_access = has_iam_permission(
            request.user, "auditlog.records.view"
        )
        events = AuditEvent.objects.select_related("actor").all()

        # Deputy Admin receives operational activity only; authentication,
        # account lifecycle, password, session, and IAM security events remain
        # visible exclusively to users with the full audit permission.
        if not has_full_audit_access:
            operational_scope = Q()
            for prefix in OPERATIONAL_EVENT_PREFIXES:
                operational_scope |= Q(event_code__startswith=prefix)
            events = events.filter(operational_scope)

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

        results = []
        for event in page.object_list:
            item = {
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
                "metadata": event.metadata,
            }
            # Network/device identifiers are security telemetry. Expose them
            # only to users granted full audit-record access.
            if has_full_audit_access:
                item.update({
                    "ip_address": event.ip_address,
                    "user_agent": event.user_agent,
                    "request_id": event.request_id,
                })
            results.append(item)

        return Response({
            "count": paginator.count,
            "page": page.number,
            "page_size": page_size,
            "results": results,
        })
