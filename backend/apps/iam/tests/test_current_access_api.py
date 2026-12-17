from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.iam.models import CommitteeMembership, MembershipRole, OrganizationalPosition, Role


class CurrentIAMAccessAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def membership_user(self, username, position_code, role_code):
        position, _ = OrganizationalPosition.objects.get_or_create(
            code=position_code,
            defaults={"name_ar": position_code, "name_en": position_code, "is_active": True},
        )
        role, _ = Role.objects.get_or_create(
            code=role_code,
            defaults={"name_ar": role_code, "name_en": role_code, "is_active": True},
        )
        user = User.objects.create_user(username=username, password="Strong-password-2026!")
        membership = CommitteeMembership.objects.create(user=user, position=position)
        MembershipRole.objects.create(membership=membership, role=role)
        return user

    def test_anonymous_user_cannot_read_access_summary(self):
        response = self.client.get("/api/iam/access/me/")
        self.assertIn(response.status_code, (401, 403))

    def test_member_receives_only_own_membership_and_effective_permissions(self):
        member = self.membership_user("access.member", "MEMBER", "MEMBER")
        self.client.force_authenticate(user=member)
        response = self.client.get("/api/iam/access/me/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["user_id"], member.pk)
        self.assertFalse(payload["is_platform_super_admin"])
        self.assertEqual(payload["membership"]["position"]["code"], "MEMBER")
        self.assertEqual(payload["membership"]["roles"], ["MEMBER"])
        self.assertIn("members.profile.view_own", payload["permissions"])
        self.assertNotIn("iam.accounts.view", payload["permissions"])
        self.assertNotIn("username", payload)

    def test_deputy_receives_account_view_but_not_account_creation(self):
        deputy = self.membership_user("access.deputy", "DEPUTY_CHAIR", "DEPUTY_ADMIN")
        self.client.force_authenticate(user=deputy)
        payload = self.client.get("/api/iam/access/me/").json()
        self.assertIn("iam.accounts.view", payload["permissions"])
        self.assertNotIn("iam.accounts.create", payload["permissions"])

    def test_admin_receives_account_management_permissions(self):
        admin = self.membership_user("access.admin", "CHAIR", "ADMIN")
        self.client.force_authenticate(user=admin)
        payload = self.client.get("/api/iam/access/me/").json()
        self.assertIn("iam.accounts.view", payload["permissions"])
        self.assertIn("iam.accounts.create", payload["permissions"])
        self.assertIn("iam.passwords.reset", payload["permissions"])

    def test_platform_super_admin_is_separate_from_committee_membership(self):
        root = User.objects.create_user(
            username="access.root",
            password="Strong-password-2026!",
            is_platform_super_admin=True,
        )
        self.client.force_authenticate(user=root)
        payload = self.client.get("/api/iam/access/me/").json()
        self.assertTrue(payload["is_platform_super_admin"])
        self.assertIsNone(payload["membership"])
        self.assertIn("iam.accounts.create", payload["permissions"])
