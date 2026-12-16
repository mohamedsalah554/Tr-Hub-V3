from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


CREATE_IMMUTABILITY_TRIGGER = """
CREATE OR REPLACE FUNCTION auditlog_reject_mutation()
RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION 'Audit events are immutable';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER auditlog_auditevent_immutable
BEFORE UPDATE OR DELETE ON auditlog_auditevent
FOR EACH ROW EXECUTE FUNCTION auditlog_reject_mutation();
"""

DROP_IMMUTABILITY_TRIGGER = """
DROP TRIGGER IF EXISTS auditlog_auditevent_immutable ON auditlog_auditevent;
DROP FUNCTION IF EXISTS auditlog_reject_mutation();
"""


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("accounts", "0004_alter_user_managers"),
    ]

    operations = [
        migrations.CreateModel(
            name="AuditEvent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("actor_username", models.CharField(blank=True, max_length=150)),
                ("event_code", models.CharField(db_index=True, max_length=100)),
                ("target_type", models.CharField(blank=True, db_index=True, max_length=100)),
                ("target_id", models.CharField(blank=True, db_index=True, max_length=100)),
                ("occurred_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("ip_address", models.GenericIPAddressField(blank=True, null=True)),
                ("user_agent", models.CharField(blank=True, max_length=512)),
                ("request_id", models.CharField(blank=True, db_index=True, max_length=64)),
                ("metadata", models.JSONField(blank=True, default=dict)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="audit_events", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-occurred_at", "-pk"]},
        ),
        migrations.AddIndex(
            model_name="auditevent",
            index=models.Index(fields=["event_code", "-occurred_at"], name="audit_event_code_time_idx"),
        ),
        migrations.AddIndex(
            model_name="auditevent",
            index=models.Index(fields=["target_type", "target_id"], name="audit_target_lookup_idx"),
        ),
        migrations.RunSQL(
            sql=CREATE_IMMUTABILITY_TRIGGER,
            reverse_sql=DROP_IMMUTABILITY_TRIGGER,
        ),
    ]
