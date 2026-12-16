from rest_framework.test import APIClient
from django.test import TestCase

from apps.accounts.models import User
from apps.auditlog.services import record_event


class AuditEventsAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.super_admin = User.objects.create_user(
            username="audit.root",
            password="Strong-audit-root-password-2026!",
            is_platform_super_admin=True,
        )
        self.member = User.objects.create_user(
            username="audit.member",
            password="Strong-audit-member-password-2026!",
        )
        record_event(
            event_code="iam.account.created",
            actor=self.super_admin,
            target_type="account",
            target_id="123",
            metadata={"position_code": "MEMBER"},
        )
        record_event(
            event_code="auth.login.succeeded",
            actor=self.member,
            target_type="account",
            target_id=str(self.member.pk),
        )

    def test_super_admin_can_view_audit_events_without_committee_membership(self):
        self.client.force_authenticate(user=self.super_admin)
        response = self.client.get("/api/auditlog/events/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(response.data["results"][0]["event_code"], "auth.login.succeeded")

    def test_member_cannot_view_audit_events(self):
        self.client.force_authenticate(user=self.member)
        response = self.client.get("/api/auditlog/events/")
        self.assertEqual(response.status_code, 403)

    def test_audit_events_can_be_filtered_and_page_size_is_bounded(self):
        self.client.force_authenticate(user=self.super_admin)
        response = self.client.get(
            "/api/auditlog/events/?event_code=iam.account.created&page_size=500"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["page_size"], 100)
        self.assertEqual(response.data["results"][0]["target"]["id"], "123")
