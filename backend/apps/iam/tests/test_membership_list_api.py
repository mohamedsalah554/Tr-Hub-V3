from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.iam.models import (
    CommitteeMembership, MembershipRole, OrganizationalPosition, Permission, Role, RolePermission,
)


class MembershipListAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = self._create_member("iam.admin", "CHAIR", "ADMIN")
        self.deputy = self._create_member("iam.deputy", "DEPUTY_CHAIR", "DEPUTY_ADMIN")
        self.member = self._create_member("iam.member", "MEMBER", "MEMBER")
        self.ended = self._create_member("iam.ended", "MEMBER", "MEMBER")
        self.ended.status = CommitteeMembership.Status.INACTIVE
        self.ended.ended_at = timezone.now()
        self.ended.end_reason = "RESIGNATION"
        self.ended.save(update_fields=["status", "ended_at", "end_reason", "updated_at"])

    def _create_member(self, username, position_code, role_code):
        user = User.objects.create_user(
            username=username,
            password="Strong-test-password-2026!",
        )
        position, _ = OrganizationalPosition.objects.get_or_create(
            code=position_code,
            defaults={"name_ar": position_code, "name_en": position_code, "sort_order": 1},
        )
        role, _ = Role.objects.get_or_create(
            code=role_code,
            defaults={"name_ar": role_code, "name_en": role_code},
        )
        membership = CommitteeMembership.objects.create(
            user=user, position=position, status=CommitteeMembership.Status.ACTIVE,
        )
        MembershipRole.objects.create(membership=membership, role=role)
        return membership

    def _create_additional_members(self, count):
        for index in range(count):
            self._create_member(f"iam.pagination.{index}", "MEMBER", "MEMBER")

    def _as(self, membership):
        self.client.force_authenticate(user=membership.user)

    def test_membership_list_returns_only_membership_fields_and_paginates(self):
        self._as(self.admin)
        response = self.client.get("/api/iam/memberships/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["count"], 4)
        self.assertEqual(len(payload["results"]), 4)
        row = payload["results"][0]
        self.assertEqual(
            set(row),
            {"membership_id", "user_id", "position", "membership_status", "role", "joined_at", "ended_at"},
        )
        self.assertNotIn("username", str(payload))
        self.assertNotIn("account_is_active", str(payload))
        self.assertNotIn("password", str(payload))

    def test_membership_list_filters_by_status_position_role_and_user_id(self):
        self._as(self.admin)
        self.assertEqual(
            self.client.get("/api/iam/memberships/?status=INACTIVE").json()["count"], 1
        )
        self.assertEqual(
            self.client.get("/api/iam/memberships/?position_code=DEPUTY_CHAIR").json()["count"], 1
        )
        self.assertEqual(
            self.client.get("/api/iam/memberships/?role_code=MEMBER").json()["count"], 2
        )
        response = self.client.get(f"/api/iam/memberships/?user_id={self.member.user_id}")
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(response.json()["results"][0]["user_id"], self.member.user_id)

    def test_membership_list_rejects_invalid_filter_and_ordering(self):
        self._as(self.admin)
        self.assertEqual(
            self.client.get("/api/iam/memberships/?status=UNKNOWN").status_code, 400
        )
        self.assertEqual(
            self.client.get("/api/iam/memberships/?user_id=not-a-number").status_code, 400
        )
        self.assertEqual(
            self.client.get("/api/iam/memberships/?ordering=username").status_code, 400
        )

    def test_membership_list_uses_twenty_results_by_default(self):
        self._create_additional_members(21)
        self._as(self.admin)
        response = self.client.get("/api/iam/memberships/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 25)
        self.assertEqual(len(response.json()["results"]), 20)
        self.assertIsNotNone(response.json()["next"])

    def test_membership_list_caps_page_size_at_one_hundred_with_more_than_one_hundred_rows(self):
        self._create_additional_members(101)
        self._as(self.admin)
        response = self.client.get("/api/iam/memberships/?page_size=500")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["count"], 105)
        self.assertEqual(len(payload["results"]), 100)
        self.assertIsNotNone(payload["next"])

    def test_zero_page_size_falls_back_to_default_without_crashing(self):
        self._create_additional_members(21)
        self._as(self.admin)
        response = self.client.get("/api/iam/memberships/?page_size=0")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["results"]), 20)

    def test_accounts_and_memberships_read_permissions_are_independent(self):
        # ADMIN retains account-list access while an explicit role DENY removes membership-list access.
        admin_role = Role.objects.get(code="ADMIN")
        memberships_permission = Permission.objects.get(
            code="iam.memberships.view"
        )
        RolePermission.objects.create(
            role=admin_role, permission=memberships_permission, effect="DENY",
            reason="Test independent read permissions.",
        )
        self._as(self.admin)
        self.assertEqual(self.client.get("/api/iam/accounts/").status_code, 200)
        self.assertEqual(self.client.get("/api/iam/memberships/").status_code, 403)

        # DEPUTY retains membership-list access while an explicit role DENY removes account-list access.
        deputy_role = Role.objects.get(code="DEPUTY_ADMIN")
        accounts_permission = Permission.objects.get(code="iam.accounts.view")
        RolePermission.objects.create(
            role=deputy_role, permission=accounts_permission, effect="DENY",
            reason="Test independent read permissions.",
        )
        self._as(self.deputy)
        self.assertEqual(self.client.get("/api/iam/memberships/").status_code, 200)
        self.assertEqual(self.client.get("/api/iam/accounts/").status_code, 403)
