"""One-time bootstrap for the first Committee ADMIN membership.

This command does not create accounts or alter the Platform Super Admin.
Run it only during initial committee setup, with an existing active account.
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.auditlog.services import record_event
from apps.iam.models import (
    CommitteeMembership,
    MembershipRole,
    OrganizationalPosition,
    Role,
)


ADMIN_POSITIONS = {
    "CHAIR",
    "GOV_COORDINATOR",
    "DEPUTY_GOV_COORDINATOR",
}


class Command(BaseCommand):
    help = "Create the first Committee ADMIN membership exactly once."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--position", required=True, choices=sorted(ADMIN_POSITIONS))

    def handle(self, *args, **options):
        username = options["username"].strip()
        position_code = options["position"]

        with transaction.atomic():
            try:
                admin_role = Role.objects.select_for_update().get(
                    code="ADMIN", is_active=True
                )
            except Role.DoesNotExist as exc:
                raise CommandError("The ADMIN role is not seeded or active.") from exc

            # Any historical ADMIN assignment permanently closes the bootstrap path.
            if MembershipRole.objects.filter(role=admin_role).exists():
                raise CommandError(
                    "Initial Committee ADMIN bootstrap has already been used."
                )

            try:
                user = User.objects.select_for_update().get(username=username)
            except User.DoesNotExist as exc:
                raise CommandError("The target username does not exist.") from exc

            if not user.is_active:
                raise CommandError("The target account must be active.")
            if user.is_platform_super_admin:
                raise CommandError(
                    "Platform Super Admin cannot be converted into a committee member."
                )
            if CommitteeMembership.objects.filter(user=user).exists():
                raise CommandError("The target account already has a committee membership.")

            try:
                position = OrganizationalPosition.objects.get(
                    code=position_code, is_active=True
                )
            except OrganizationalPosition.DoesNotExist as exc:
                raise CommandError("The selected organizational position is unavailable.") from exc

            membership = CommitteeMembership.objects.create(
                user=user,
                position=position,
                status=CommitteeMembership.Status.ACTIVE,
                joined_at=timezone.now(),
            )
            MembershipRole.objects.create(
                membership=membership,
                role=admin_role,
                assigned_by=None,
            )
            record_event(
                event_code="iam.bootstrap.committee_admin",
                target_type="committee_membership",
                target_id=membership.pk,
                metadata={
                    "username": user.username,
                    "position_code": position.code,
                    "role_code": admin_role.code,
                    "bootstrap_source": "one_time_management_command",
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Initial Committee ADMIN created for {username} ({position_code})."
            )
        )
