from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.accounts.security import create_member_account
from apps.auditlog.services import record_event
from apps.iam.models import CommitteeMembership, MembershipRole, OrganizationalPosition, Role
from apps.iam.views import POSITION_ROLE_MAP, no_store, serialize_membership


BOOTSTRAP_ADMIN_POSITIONS = frozenset(
    {"CHAIR", "GOV_COORDINATOR", "DEPUTY_GOV_COORDINATOR"}
)


def is_bootstrapped():
    return MembershipRole.objects.filter(role__code="ADMIN").exists()


class FirstCommitteeAdminBootstrapView(APIView):
    """In-system, one-time setup for the first Committee ADMIN."""

    permission_classes = [IsAuthenticated]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if not request.user.is_authenticated or not request.user.is_platform_super_admin:
            raise PermissionDenied("Platform Super Admin access is required.")

    def get(self, request):
        positions = OrganizationalPosition.objects.filter(
            code__in=BOOTSTRAP_ADMIN_POSITIONS, is_active=True
        ).order_by("sort_order", "code")
        return Response({
            "bootstrapped": is_bootstrapped(),
            "positions": [
                {"code": item.code, "name_ar": item.name_ar, "name_en": item.name_en}
                for item in positions
            ],
        })

    def post(self, request):
        username = request.data.get("username")
        position_code = request.data.get("position_code")
        if not isinstance(username, str) or not isinstance(position_code, str):
            return Response({"detail": "Username and position_code are required."}, status=400)
        username = username.strip()
        position_code = position_code.strip().upper()
        if not username or position_code not in BOOTSTRAP_ADMIN_POSITIONS:
            return Response({"detail": "A username and an eligible leadership position are required."}, status=400)
        try:
            User._meta.get_field("username").clean(username, None)
        except ValidationError as exc:
            return Response({"detail": list(exc.messages)}, status=400)

        try:
            with transaction.atomic():
                # Serialize setup attempts against the single platform root account.
                User.objects.select_for_update().get(
                    pk=request.user.pk, is_platform_super_admin=True, is_active=True
                )
                admin_role = Role.objects.select_for_update().get(code="ADMIN", is_active=True)
                if MembershipRole.objects.filter(role=admin_role).exists():
                    return Response({"detail": "The first Committee ADMIN has already been created."}, status=409)
                if User.objects.filter(username__iexact=username).exists():
                    return Response({"detail": "This username is already in use."}, status=409)
                position = OrganizationalPosition.objects.get(code=position_code, is_active=True)
                role_code = POSITION_ROLE_MAP[position_code]
                if role_code != admin_role.code:
                    return Response({"detail": "The selected position is not mapped to ADMIN."}, status=400)

                user, temporary_password = create_member_account(username)
                membership = CommitteeMembership.objects.create(
                    user=user,
                    position=position,
                    status=CommitteeMembership.Status.ACTIVE,
                    joined_at=timezone.now(),
                )
                MembershipRole.objects.create(
                    membership=membership, role=admin_role, assigned_by=request.user
                )
                record_event(
                    event_code="iam.bootstrap.committee_admin",
                    actor=request.user,
                    target_type="committee_membership",
                    target_id=membership.pk,
                    request=request,
                    metadata={
                        "username": user.username,
                        "position_code": position.code,
                        "role_code": admin_role.code,
                        "bootstrap_source": "in_system_super_admin_ui",
                    },
                )
        except User.DoesNotExist:
            return Response({"detail": "An active Platform Super Admin is required."}, status=403)
        except (Role.DoesNotExist, OrganizationalPosition.DoesNotExist):
            return Response({"detail": "The selected position or ADMIN role is unavailable."}, status=400)
        except IntegrityError:
            return Response({"detail": "The first Committee ADMIN could not be created."}, status=409)

        return no_store(Response({
            "member": serialize_membership(membership),
            "temporary_password": temporary_password,
            "must_change_password": True,
            "password_notice": "This password is shown once. Share it securely with the member.",
        }, status=201))
