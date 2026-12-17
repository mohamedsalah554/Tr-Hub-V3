from django.contrib.auth import get_user_model
from django.db import DatabaseError, transaction
from django.test import TestCase

from apps.auditlog.models import AuditEvent
from apps.auditlog.services import record_event


User = get_user_model()


class AuditEventTests(TestCase):
    def setUp(self):
        self.actor = User.objects.create_user(username="auditor", password="StrongPassword123!")

    def test_record_event_persists_actor_target_and_safe_metadata(self):
        event = record_event(
            event_code="iam.account.created",
            actor=self.actor,
            target_type="account",
            target_id="42",
            metadata={
                "source": "admin_panel",
                "temporary_password": "must-not-be-stored",
                "nested": {"access_token": "must-not-be-stored", "password_hash": "must-not-be-stored", "session_key": "must-not-be-stored", "count": 2},
            },
        )
        self.assertEqual(event.actor_id, self.actor.pk)
        self.assertEqual(event.actor_username, "auditor")
        self.assertEqual(event.target_type, "account")
        self.assertEqual(event.target_id, "42")
        self.assertEqual(event.metadata, {"source": "admin_panel", "nested": {"count": 2}})
        self.assertNotIn("must-not-be-stored", str(event.metadata))

    def test_event_code_is_validated(self):
        with self.assertRaises(ValueError):
            record_event(event_code="IAM Account Created", actor=self.actor)

    def test_model_save_and_delete_are_immutable(self):
        event = record_event(event_code="iam.account.updated", actor=self.actor)
        event.metadata = {"changed": True}
        with self.assertRaises(RuntimeError):
            event.save()
        with self.assertRaises(RuntimeError):
            event.delete()

    def test_queryset_mutations_are_blocked(self):
        event = record_event(event_code="iam.account.disabled", actor=self.actor)
        with self.assertRaises(RuntimeError):
            AuditEvent.objects.filter(pk=event.pk).update(event_code="iam.account.enabled")
        with self.assertRaises(RuntimeError):
            AuditEvent.objects.filter(pk=event.pk).delete()

    def test_database_trigger_rejects_raw_sql_mutation(self):
        event = record_event(event_code="iam.account.reset", actor=self.actor)
        # A raw SQL path must not bypass the append-only database invariant.
        from django.db import connection
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE auditlog_auditevent SET event_code = %s WHERE id = %s",
                        ["tampered.event", event.pk],
                    )


    def test_bulk_update_is_rejected_for_audit_events(self):
        event = record_event(event_code="iam.account.bulk_update_guard", actor=self.actor)
        event.event_code = "tampered.bulk_update"
        with self.assertRaises(RuntimeError):
            AuditEvent.objects.bulk_update([event], ["event_code"])
        event.refresh_from_db()
        self.assertEqual(event.event_code, "iam.account.bulk_update_guard")
