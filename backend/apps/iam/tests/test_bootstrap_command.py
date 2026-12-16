from io import StringIO

from django.core.management import call_command, CommandError
from django.test import TestCase
from django.utils import timezone

from apps.accounts.models import User
from apps.auditlog.models import AuditEvent
from apps.iam.models import CommitteeMembership, MembershipRole, Role


class BootstrapCommitteeAdminCommandTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="first.chair", password="StrongPassword123!"
        )

    def run_command(self, username="first.chair", position="CHAIR"):
        output = StringIO()
        call_command(
            "bootstrap_committee_admin",
            username=username,
            position=position,
            stdout=output,
        )
        return output.getvalue()

    def test_bootstraps_first_admin_and_writes_audit_event(self):
        output = self.run_command()

        membership = CommitteeMembership.objects.get(user=self.user)
        assignment = MembershipRole.objects.get(membership=membership)

        self.assertEqual(membership.position.code, "CHAIR")
        self.assertEqual(assignment.role.code, "ADMIN")
        self.assertIn("Initial Committee ADMIN created", output)
        event = AuditEvent.objects.get(event_code="iam.bootstrap.committee_admin")
        self.assertEqual(event.target_id, str(membership.pk))
        self.assertEqual(event.metadata["username"], self.user.username)

    def test_bootstrap_cannot_be_reused_even_if_assignment_is_revoked(self):
        self.run_command()
        MembershipRole.objects.filter(membership__user=self.user).update(
            revoked_at=timezone.now()
        )
        another = User.objects.create_user(
            username="second.chair", password="StrongPassword123!"
        )
        with self.assertRaises(CommandError):
            self.run_command(username=another.username)

    def test_platform_super_admin_cannot_be_bootstrapped_as_committee_admin(self):
        self.user.is_platform_super_admin = True
        self.user.save(update_fields=["is_platform_super_admin"])
        with self.assertRaises(CommandError):
            self.run_command()
        self.assertFalse(CommitteeMembership.objects.filter(user=self.user).exists())

    def test_member_position_is_not_accepted_for_admin_bootstrap(self):
        with self.assertRaises(CommandError):
            self.run_command(position="MEMBER")
        self.assertFalse(CommitteeMembership.objects.filter(user=self.user).exists())
