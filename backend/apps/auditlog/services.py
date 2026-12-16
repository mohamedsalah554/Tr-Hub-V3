"""Safe append-only audit event creation helpers."""
import re
from collections.abc import Mapping

from django.utils import timezone

from apps.auditlog.models import AuditEvent


SENSITIVE_KEY_PARTS = (
    "password", "passwd", "secret", "token", "credential",
    "authorization", "cookie", "api_key", "private_key",
)
EVENT_CODE_RE = re.compile(r"^[a-z][a-z0-9_.-]{2,99}$")


def _safe_value(value, depth=0):
    if depth > 5:
        return "[TRUNCATED]"
    if value is None or isinstance(value, (bool, int, float)):
        return value
    if isinstance(value, str):
        return value[:1000]
    if isinstance(value, Mapping):
        safe = {}
        for key, item in list(value.items())[:50]:
            key_text = str(key)[:100]
            normalized = key_text.lower().replace("-", "_")
            if any(part in normalized for part in SENSITIVE_KEY_PARTS):
                continue
            safe[key_text] = _safe_value(item, depth + 1)
        return safe
    if isinstance(value, (list, tuple)):
        return [_safe_value(item, depth + 1) for item in value[:50]]
    return str(value)[:500]


def record_event(*, event_code, actor=None, target_type="", target_id="", metadata=None, request=None, request_id=""):
    """Persist one audit event; callers must pass only non-secret business context."""
    if not isinstance(event_code, str) or not EVENT_CODE_RE.fullmatch(event_code):
        raise ValueError("event_code must be a lowercase dotted event identifier.")

    actor_username = ""
    if actor is not None and getattr(actor, "is_authenticated", False):
        actor_username = str(actor.get_username())[:150]

    ip_address = None
    user_agent = ""
    if request is not None:
        forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR", "")
        candidate_ip = forwarded_for.split(",")[0].strip() if forwarded_for else request.META.get("REMOTE_ADDR")
        # GenericIPAddressField validates the value; malformed proxy headers are ignored.
        from django.core.exceptions import ValidationError
        from django.core.validators import validate_ipv46_address
        try:
            if candidate_ip:
                validate_ipv46_address(candidate_ip)
                ip_address = candidate_ip
        except ValidationError:
            ip_address = None
        user_agent = request.META.get("HTTP_USER_AGENT", "")[:512]
        request_id = request_id or str(getattr(request, "request_id", "") or "")[:64]

    return AuditEvent.objects.create(
        actor=actor if actor is not None and getattr(actor, "is_authenticated", False) else None,
        actor_username=actor_username,
        event_code=event_code,
        target_type=str(target_type)[:100],
        target_id=str(target_id)[:100],
        ip_address=ip_address,
        user_agent=user_agent,
        request_id=str(request_id)[:64],
        metadata=_safe_value(metadata or {}),
    )
