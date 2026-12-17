from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.auditlog.services import record_event
from apps.iam.models import CommitteeMembership, MembershipRole, OrganizationalPosition, Role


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
        self.deputy = User.objects.create_user(
            username="audit.deputy",
            password="Strong-audit-deputy-password-2026!",
        )
        deputy_position = OrganizationalPosition.objects.get(code="DEPUTY_CHAIR")
        deputy_role = Role.objects.get(code="DEPUTY_ADMIN")
        deputy_membership = CommitteeMembership.objects.create(
            user=self.deputy,
            position=deputy_position,
            status=CommitteeMembership.Status.ACTIVE,
        )
        MembershipRole.objects.create(
            membership=deputy_membership,
            role=deputy_role,
            assigned_by=self.super_admin,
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
        record_event(
            event_code="training.program.created",
            actor=self.deputy,
            target_type="training_program",
            target_id="TR-001",
            metadata={"program_name": "Introductory Training"},
        )

    def test_super_admin_can_view_full_audit_events_without_committee_membership(self):
        self.client.force_authenticate(user=self.super_admin)
        response = self.client.get("/api/auditlog/events/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 3)
        self.assertEqual(response.data["results"][0]["event_code"], "training.program.created")
        self.assertIn("ip_address", response.data["results"][0])
        self.assertIn("user_agent", response.data["results"][0])
        self.assertIn("request_id", response.data["results"][0])

    def test_deputy_can_view_operational_events_but_not_security_events(self):
        self.client.force_authenticate(user=self.deputy)
        response = self.client.get("/api/auditlog/events/")
        self.assertEqual(response.status_code, 200)
        event_codes = {event["event_code"] for event in response.data["results"]}
        self.assertEqual(event_codes, {"training.program.created"})
        self.assertNotIn("auth.login.succeeded", event_codes)
        self.assertNotIn("iam.account.created", event_codes)
        # Operational viewers do not receive network/device security telemetry.
        self.assertNotIn("ip_address", response.data["results"][0])
        self.assertNotIn("user_agent", response.data["results"][0])
        self.assertNotIn("request_id", response.data["results"][0])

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
