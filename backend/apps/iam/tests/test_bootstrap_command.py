from io import StringIO

from django.core.management import call_command, CommandError
from django.test import TestCase

from apps.accounts.models import User
from apps.auditlog.models import AuditEvent
from apps.iam.models import CommitteeMembership, MembershipRole


class BootstrapCommitteeAdminCommandTests(TestCase):
    def setUp(self):
        self.super_admin = User.objects.create_user(
            username="platform.root",
            password="Strong-platform-password-2026!",
            is_platform_super_admin=True,
        )

    def run_command(self, username="first.chair", position="CHAIR", approved_by="platform.root"):
        output = StringIO()
        call_command(
            "bootstrap_committee_admin",
            username=username,
            position_code=position,
            approved_by=approved_by,
            stdout=output,
        )
        return output.getvalue()

    def test_bootstraps_first_admin_account_and_writes_audit_event(self):
        output = self.run_command()
        user = User.objects.get(username="first.chair")
        membership = CommitteeMembership.objects.get(user=user)
        assignment = MembershipRole.objects.get(membership=membership)

        self.assertTrue(user.must_change_password)
        self.assertFalse(user.is_platform_super_admin)
        self.assertEqual(membership.position.code, "CHAIR")
        self.assertEqual(assignment.role.code, "ADMIN")
        self.assertEqual(assignment.assigned_by, self.super_admin)
        self.assertIn("Temporary password (shown once):", output)
        event = AuditEvent.objects.get(event_code="iam.bootstrap.committee_admin")
        self.assertEqual(event.actor, self.super_admin)
        self.assertEqual(event.target_id, str(membership.pk))
        self.assertEqual(event.metadata["username"], user.username)

    def test_bootstrap_cannot_be_reused_even_if_first_role_is_revoked(self):
        self.run_command()
        membership = CommitteeMembership.objects.get(user__username="first.chair")
        MembershipRole.objects.filter(membership=membership).update(revoked_at=membership.created_at)
        with self.assertRaises(CommandError):
            self.run_command(username="second.chair")

    def test_requires_active_platform_super_admin_approval(self):
        with self.assertRaises(CommandError):
            self.run_command(approved_by="unknown.user")
        self.assertFalse(CommitteeMembership.objects.exists())

    def test_platform_super_admin_cannot_be_reused_as_committee_admin(self):
        with self.assertRaises(CommandError):
            self.run_command(username="platform.root")
        self.assertFalse(CommitteeMembership.objects.filter(user=self.super_admin).exists())

    def test_non_admin_position_is_rejected(self):
        with self.assertRaises(CommandError):
            self.run_command(position="DEPUTY_CHAIR")
        self.assertFalse(CommitteeMembership.objects.exists())
