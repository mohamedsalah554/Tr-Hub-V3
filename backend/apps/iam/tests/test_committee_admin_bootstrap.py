from io import StringIO
from unittest.mock import patch

from django.core.management import call_command, CommandError
from django.test import TestCase

from apps.accounts.models import User
from apps.iam.models import CommitteeMembership, MembershipRole


class CommitteeAdminBootstrapCommandTests(TestCase):
    def setUp(self):
        self.super_admin = User.objects.create_user(
            username="platform.root",
            password="Strong-platform-password-2026!",
            is_platform_super_admin=True,
        )

    def run_bootstrap(self, username="first.chair", position="CHAIR", approved_by="platform.root"):
        output = StringIO()
        with patch(
            "apps.iam.management.commands.bootstrap_committee_admin.getpass",
            side_effect=["Strong-first-admin-password-2026!", "Strong-first-admin-password-2026!"],
        ):
            call_command(
                "bootstrap_committee_admin",
                username=username,
                position_code=position,
                approved_by=approved_by,
                stdout=output,
            )
        return output.getvalue()

    def test_bootstrap_creates_first_admin_account_and_membership(self):
        output = self.run_bootstrap()
        user = User.objects.get(username="first.chair")
        membership = CommitteeMembership.objects.get(user=user)
        assignment = MembershipRole.objects.get(membership=membership)

        self.assertTrue(user.must_change_password)
        self.assertFalse(user.is_platform_super_admin)
        self.assertEqual(membership.position.code, "CHAIR")
        self.assertEqual(assignment.role.code, "ADMIN")
        self.assertEqual(assignment.assigned_by, self.super_admin)
        self.assertIn("Temporary password (shown once):", output)

    def test_bootstrap_cannot_run_twice(self):
        self.run_bootstrap()
        with self.assertRaises(CommandError):
            self.run_bootstrap(username="second.chair")

    def test_bootstrap_requires_active_platform_super_admin_approval(self):
        with self.assertRaises(CommandError):
            self.run_bootstrap(approved_by="unknown.user")
        self.assertFalse(CommitteeMembership.objects.exists())

    def test_bootstrap_rejects_non_admin_position(self):
        with self.assertRaises(CommandError):
            self.run_bootstrap(position="DEPUTY_CHAIR")
        self.assertFalse(CommitteeMembership.objects.exists())

    def test_bootstrap_closes_if_any_committee_membership_already_exists(self):
        member = User.objects.create_user(
            username="existing.member",
            password="Strong-existing-member-password-2026!",
        )
        from apps.iam.models import OrganizationalPosition
        position = OrganizationalPosition.objects.get(code="MEMBER")
        CommitteeMembership.objects.create(user=member, position=position)

        with self.assertRaises(CommandError):
            self.run_bootstrap()
        self.assertFalse(User.objects.filter(username="first.chair").exists())
