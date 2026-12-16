from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction
from getpass import getpass

from apps.accounts.models import User
from apps.accounts.security import create_member_account
from apps.iam.models import CommitteeMembership, MembershipRole, OrganizationalPosition, Role


ADMIN_BOOTSTRAP_POSITIONS = frozenset({
    "CHAIR",
    "GOV_COORDINATOR",
    "DEPUTY_GOV_COORDINATOR",
})


class Command(BaseCommand):
    help = "Create the first committee ADMIN account once during secure internal setup."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--position-code", required=True, choices=sorted(ADMIN_BOOTSTRAP_POSITIONS))
        parser.add_argument("--approved-by", required=True, help="Existing active Platform Super Admin username.")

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

        if User.objects.filter(username__iexact=username).exists():
            raise CommandError("This username is already in use.")

        password = getpass("Temporary password for the first Committee ADMIN: ")
        confirmation = getpass("Confirm temporary password: ")
        if not password or password != confirmation:
            raise CommandError("Passwords are empty or do not match.")
        try:
            validate_password(password, user=User(username=username))
        except ValidationError as exc:
            raise CommandError(" ".join(exc.messages)) from exc

        try:
            with transaction.atomic():
                # Lock the single platform root account to serialize bootstrap attempts.
                platform_admin = User.objects.select_for_update().get(
                    username=approved_by,
                    is_platform_super_admin=True,
                    is_active=True,
                )
                if CommitteeMembership.objects.exists():
                    raise CommandError(
                        "Committee bootstrap is closed because a membership already exists."
                    )

                position = OrganizationalPosition.objects.get(
                    code=position_code, is_active=True
                )
                admin_role = Role.objects.get(code="ADMIN", is_active=True)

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
        except User.DoesNotExist as exc:
            raise CommandError("An active Platform Super Admin must approve this bootstrap.") from exc
        except (OrganizationalPosition.DoesNotExist, Role.DoesNotExist) as exc:
            raise CommandError("The requested position or ADMIN role is not seeded.") from exc
        except IntegrityError as exc:
            raise CommandError("Committee ADMIN bootstrap could not be completed.") from exc

        self.stdout.write(self.style.SUCCESS(
            f"First Committee ADMIN '{user.username}' created at position {position_code}."
        ))
        self.stdout.write(f"Temporary password (shown once): {temporary_password}")
        self.stdout.write("The account must change this password at first login.")
