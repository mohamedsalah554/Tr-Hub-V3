from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.auditlog.models import AuditEvent
from apps.iam.models import CommitteeMembership, MembershipRole, OrganizationalPosition, Role


class FirstCommitteeAdminBootstrapAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.super_admin = User.objects.create_user(
            username="platform.root",
            password="Strong-platform-password-2026!",
            is_platform_super_admin=True,
        )
        self.client.force_authenticate(user=self.super_admin)
        self.admin_role, _ = Role.objects.get_or_create(
            code="ADMIN", defaults={"name_ar": "مدير", "name_en": "Admin", "is_active": True}
        )
        for code in ("CHAIR", "GOV_COORDINATOR", "DEPUTY_GOV_COORDINATOR"):
            OrganizationalPosition.objects.get_or_create(
                code=code, defaults={
                    "name_ar": code, "name_en": code.replace("_", " ").title(),
                    "sort_order": 1, "is_active": True,
                }
            )

    def test_super_admin_can_check_bootstrap_status_and_positions(self):
        response = self.client.get("/api/iam/committee-admin/bootstrap/")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["bootstrapped"])
        self.assertEqual(len(response.json()["positions"]), 3)

    def test_non_super_admin_cannot_use_bootstrap_endpoint(self):
        member = User.objects.create_user(
            username="ordinary.member", password="Strong-member-password-2026!"
        )
        self.client.force_authenticate(user=member)
        response = self.client.get("/api/iam/committee-admin/bootstrap/")
        self.assertEqual(response.status_code, 403)

    def test_super_admin_creates_first_committee_admin_from_system(self):
        response = self.client.post(
            "/api/iam/committee-admin/bootstrap/",
            {"username": "first.chair", "position_code": "CHAIR"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        payload = response.json()
        created = User.objects.get(username="first.chair")
        membership = CommitteeMembership.objects.get(user=created)
        self.assertTrue(created.must_change_password)
        self.assertTrue(created.check_password(payload["temporary_password"]))
        self.assertFalse(created.is_platform_super_admin)
        self.assertEqual(membership.position.code, "CHAIR")
        assignment = MembershipRole.objects.get(membership=membership)
        self.assertEqual(assignment.role.code, "ADMIN")
        self.assertEqual(assignment.assigned_by, self.super_admin)
        self.assertFalse(CommitteeMembership.objects.filter(user=self.super_admin).exists())
        self.assertEqual(response["Cache-Control"], "no-store, private")
        event = AuditEvent.objects.get(event_code="iam.bootstrap.committee_admin")
        self.assertEqual(event.actor, self.super_admin)
        self.assertEqual(event.metadata["bootstrap_source"], "in_system_super_admin_ui")
        status = self.client.get("/api/iam/committee-admin/bootstrap/")
        self.assertTrue(status.json()["bootstrapped"])

    def test_bootstrap_is_one_time_even_after_admin_role_revocation(self):
        self.client.post(
            "/api/iam/committee-admin/bootstrap/",
            {"username": "first.chair", "position_code": "CHAIR"},
            format="json",
        )
        assignment = MembershipRole.objects.get(membership__user__username="first.chair")
        assignment.revoked_at = assignment.assigned_at
        assignment.save(update_fields=["revoked_at"])
        response = self.client.post(
            "/api/iam/committee-admin/bootstrap/",
            {"username": "second.chair", "position_code": "GOV_COORDINATOR"},
            format="json",
        )
        self.assertEqual(response.status_code, 409)
        self.assertFalse(User.objects.filter(username="second.chair").exists())

    def test_super_admin_cannot_assign_itself_as_committee_admin(self):
        response = self.client.post(
            "/api/iam/committee-admin/bootstrap/",
            {"username": self.super_admin.username, "position_code": "CHAIR"},
            format="json",
        )
        self.assertEqual(response.status_code, 409)
        self.assertFalse(CommitteeMembership.objects.filter(user=self.super_admin).exists())

    def test_non_admin_position_is_rejected(self):
        response = self.client.post(
            "/api/iam/committee-admin/bootstrap/",
            {"username": "deputy.chair", "position_code": "DEPUTY_CHAIR"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.filter(username="deputy.chair").exists())
