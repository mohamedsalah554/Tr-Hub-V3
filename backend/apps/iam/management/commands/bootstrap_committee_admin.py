"""One-time, Super-Admin-approved bootstrap for the first Committee ADMIN."""
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction

from apps.accounts.models import User
from apps.accounts.security import create_member_account
from apps.auditlog.services import record_event
from apps.iam.models import CommitteeMembership, MembershipRole, OrganizationalPosition, Role


ADMIN_POSITIONS = frozenset({"CHAIR", "GOV_COORDINATOR", "DEPUTY_GOV_COORDINATOR"})


class Command(BaseCommand):
    help = "Create the first Committee ADMIN account exactly once during secure setup."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--position-code", required=True, choices=sorted(ADMIN_POSITIONS))
        parser.add_argument("--approved-by", required=True, help="Active Platform Super Admin username.")

    def handle(self, *args, **options):
        username = options["username"].strip()
        approved_by = options["approved_by"].strip()
        position_code = options["position_code"]
        if not username or not approved_by:
            raise CommandError("Username and approving Super Admin are required.")

        username_field = User._meta.get_field("username")
        try:
            username_field.clean(username, None)
        except ValidationError as exc:
            raise CommandError(" ".join(exc.messages)) from exc

        try:
            with transaction.atomic():
                # Lock the one platform root row to serialize concurrent bootstrap attempts.
                platform_admin = User.objects.select_for_update().get(
                    username=approved_by,
                    is_platform_super_admin=True,
                    is_active=True,
                )
                admin_role = Role.objects.select_for_update().get(code="ADMIN", is_active=True)
                # Historical assignments count too: revoking the first ADMIN never reopens bootstrap.
                if MembershipRole.objects.filter(role=admin_role).exists():
                    raise CommandError("The first Committee ADMIN has already been bootstrapped.")

                position = OrganizationalPosition.objects.get(code=position_code, is_active=True)
                if User.objects.filter(username__iexact=username).exists():
                    raise CommandError("This username is already in use.")

                user, temporary_password = create_member_account(username)
                membership = CommitteeMembership.objects.create(
                    user=user,
                    position=position,
                    status=CommitteeMembership.Status.ACTIVE,
                )
                MembershipRole.objects.create(
                    membership=membership,
                    role=admin_role,
                    assigned_by=platform_admin,
                )
                record_event(
                    event_code="iam.bootstrap.committee_admin",
                    actor=platform_admin,
                    target_type="committee_membership",
                    target_id=membership.pk,
                    metadata={
                        "username": user.username,
                        "position_code": position.code,
                        "role_code": admin_role.code,
                        "bootstrap_source": "one_time_management_command",
                    },
                )
        except User.DoesNotExist as exc:
            raise CommandError("An active Platform Super Admin must approve this bootstrap.") from exc
        except (Role.DoesNotExist, OrganizationalPosition.DoesNotExist) as exc:
            raise CommandError("The selected position or ADMIN role is unavailable.") from exc
        except IntegrityError as exc:
            raise CommandError("Committee ADMIN bootstrap could not be completed.") from exc

        self.stdout.write(self.style.SUCCESS(
            f"Initial Committee ADMIN '{username}' created at position {position_code}."
        ))
        self.stdout.write(f"Temporary password (shown once): {temporary_password}")
        self.stdout.write("The account must change this password at first login.")
