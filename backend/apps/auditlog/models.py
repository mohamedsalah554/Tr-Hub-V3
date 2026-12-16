from django.conf import settings
from django.db import models


class ImmutableAuditQuerySet(models.QuerySet):
    def update(self, **kwargs):
        raise RuntimeError("Audit events are immutable.")

    def delete(self):
        raise RuntimeError("Audit events cannot be deleted.")

    def bulk_update(self, objs, fields, batch_size=None):
        raise RuntimeError("Audit events are immutable.")


class AuditEventManager(models.Manager.from_queryset(ImmutableAuditQuerySet)):
    pass


class AuditEvent(models.Model):
    """Append-only security and operational event record."""

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="audit_events",
    )
    actor_username = models.CharField(max_length=150, blank=True)
    event_code = models.CharField(max_length=100, db_index=True)
    target_type = models.CharField(max_length=100, blank=True, db_index=True)
    target_id = models.CharField(max_length=100, blank=True, db_index=True)
    occurred_at = models.DateTimeField(auto_now_add=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    request_id = models.CharField(max_length=64, blank=True, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    objects = AuditEventManager()

    class Meta:
        ordering = ["-occurred_at", "-pk"]
        indexes = [
            models.Index(fields=["event_code", "-occurred_at"], name="audit_event_code_time_idx"),
            models.Index(fields=["target_type", "target_id"], name="audit_target_lookup_idx"),
        ]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise RuntimeError("Audit events are immutable.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise RuntimeError("Audit events cannot be deleted.")

    def __str__(self):
        return f"{self.event_code}#{self.pk}"
