from django.contrib import admin

from apps.auditlog.models import AuditEvent


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ("id", "occurred_at", "event_code", "actor_username", "target_type", "target_id")
    list_filter = ("event_code", "target_type")
    search_fields = ("actor_username", "event_code", "target_type", "target_id", "request_id")
    readonly_fields = tuple(field.name for field in AuditEvent._meta.fields)
    ordering = ("-occurred_at", "-pk")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
