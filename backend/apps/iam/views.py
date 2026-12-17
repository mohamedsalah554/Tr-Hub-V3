from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.auditlog.services import record_event
from apps.accounts.security import (
    create_member_account,
    reset_user_password_with_temporary_password,
    revoke_all_sessions,
)
from apps.iam.api_permissions import HasIAMPermission
from apps.iam.authorization import has_iam_permission
from apps.iam.models import (
    CommitteeMembership,
    MembershipPermissionGrant,
    MembershipRole,
    OrganizationalPosition,
    Role,
)


ADMIN_POSITION_CODES = frozenset({"CHAIR", "GOV_COORDINATOR", "DEPUTY_GOV_COORDINATOR"})


def lock_admin_position_rows():
    """Serialize operations that can change the active ADMIN population."""
    positions = list(
        OrganizationalPosition.objects.select_for_update()
        .filter(code__in=ADMIN_POSITION_CODES)
        .order_by("code")
    )
    return len(positions) == len(ADMIN_POSITION_CODES) and all(
        position.is_active for position in positions
    )

POSITION_ROLE_MAP = {
    "CHAIR": "ADMIN",
    "DEPUTY_CHAIR": "DEPUTY_ADMIN",
    "GOV_COORDINATOR": "ADMIN",
    "DEPUTY_GOV_COORDINATOR": "ADMIN",
    "MEMBER": "MEMBER",
}


def serialize_membership(membership):
    return {
        "id": membership.pk,
        "user_id": membership.user_id,
        "username": membership.user.username,
        "display_name": membership.user.display_name,
        "account_is_active": membership.user.is_active,
        "membership_status": membership.status,
        "position": {
            "code": membership.position.code,
            "name_ar": membership.position.name_ar,
            "name_en": membership.position.name_en,
        },
        "roles": list(
            membership.role_assignments.filter(
                revoked_at__isnull=True, role__is_active=True
            ).order_by("role__code").values_list("role__code", flat=True)
        ),
        "created_at": membership.created_at,
        "updated_at": membership.updated_at,
    }


def no_store(response):
    response["Cache-Control"] = "no-store, private"
    response["Pragma"] = "no-cache"
    return response


class MemberAccountsView(APIView):
    permission_classes = [IsAuthenticated, HasIAMPermission]

    def get_required_permission(self, request):
        return {
            "GET": "iam.accounts.view",
            "POST": "iam.accounts.create",
        }.get(request.method)

    def get(self, request):
        accounts = User.objects.filter(
            committee_membership__isnull=False,
            is_platform_super_admin=False,
        ).order_by("username")
        query = request.query_params.get("q", "").strip()
        if query:
            accounts = accounts.filter(username__icontains=query)
        return Response({
            "results": [
                {
                    "user_id": account.pk,
                    "username": account.username,
                    "account_is_active": account.is_active,
                    "must_change_password": account.must_change_password,
                }
                for account in accounts
            ]
        })

    def post(self, request):
        if not has_iam_permission(request.user, "iam.positions.assign"):
            return Response(
                {"detail": "You cannot assign organizational positions."},
                status=403,
            )

        username = request.data.get("username")
        position_code = request.data.get("position_code")
        if not isinstance(username, str) or not isinstance(position_code, str):
            return Response(
                {"detail": "Username and position_code are required."}, status=400
            )
        username = username.strip()
        position_code = position_code.strip().upper()
        if not username or not position_code:
            return Response(
                {"detail": "Username and position_code are required."}, status=400
            )
        if "role_code" in request.data or "is_platform_super_admin" in request.data:
            return Response(
                {"detail": "System roles are derived from the approved position mapping."},
                status=400,
            )

        username_field = User._meta.get_field("username")
        try:
            username_field.clean(username, None)
        except ValidationError as exc:
            return Response({"detail": list(exc.messages)}, status=400)

        role_code = POSITION_ROLE_MAP.get(position_code)
        if role_code is None:
            return Response({"detail": "Unknown organizational position."}, status=400)

        is_platform_super_admin = request.user.is_platform_super_admin
        if role_code == "ADMIN" and not is_platform_super_admin:
            return Response(
                {"detail": "Only Platform Super Admin can appoint an ADMIN position."},
                status=403,
            )

        try:
            role = Role.objects.get(code=role_code, is_active=True)
        except Role.DoesNotExist:
            return Response(
                {"detail": "The mapped system role is unavailable."}, status=400
            )

        if User.objects.filter(username=username).exists():
            return Response({"detail": "This username is already in use."}, status=409)

        try:
            with transaction.atomic():
                if role_code == "ADMIN":
                    if not lock_admin_position_rows():
                        return Response(
                            {"detail": "The three ADMIN positions are not fully configured."},
                            status=409,
                        )
                    active_admin_count = CommitteeMembership.objects.filter(
                        status=CommitteeMembership.Status.ACTIVE,
                        user__is_active=True,
                        role_assignments__revoked_at__isnull=True,
                        role_assignments__role__code="ADMIN",
                        role_assignments__role__is_active=True,
                    ).distinct().count()
                    if active_admin_count >= len(ADMIN_POSITION_CODES):
                        return Response(
                            {"detail": "All three ADMIN positions are already occupied."},
                            status=409,
                        )

                position = OrganizationalPosition.objects.select_for_update().get(
                    code=position_code, is_active=True
                )
                if position_code != "MEMBER" and CommitteeMembership.objects.filter(
                    position=position,
                    status=CommitteeMembership.Status.ACTIVE,
                    user__is_active=True,
                ).exists():
                    return Response(
                        {"detail": "This organizational position already has an active holder."},
                        status=409,
                    )

                user, temporary_password = create_member_account(username)
                membership = CommitteeMembership.objects.create(
                    user=user,
                    position=position,
                    status=CommitteeMembership.Status.ACTIVE,
                    joined_at=timezone.now(),
                )
                MembershipRole.objects.create(
                    membership=membership,
                    role=role,
                    assigned_by=request.user,
                )

                record_event(
                    event_code="iam.account.created",
                    actor=request.user,
                    target_type="account",
                    target_id=user.pk,
                    request=request,
                    metadata={
                        "username": user.username,
                        "position_code": position.code,
                        "role_code": role.code,
                    },
                )
        except IntegrityError:
            return Response(
                {"detail": "The account could not be created because a related record already exists."},
                status=409,
            )

        response = Response(
            {
                "member": {
                    "user_id": user.pk,
                    "membership_id": membership.pk,
                },
                "temporary_password": temporary_password,
                "password_notice": "This password is shown once. Share it securely with the member.",
            },
            status=201,
        )
        return no_store(response)



class MembershipPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class MembershipListView(APIView):
    permission_classes = [IsAuthenticated, HasIAMPermission]
    required_permission = "iam.memberships.view"
    pagination_class = MembershipPagination

    def get(self, request):
        memberships = (
            CommitteeMembership.objects.select_related("position")
            .prefetch_related("role_assignments__role")
            .all()
        )

        status = request.query_params.get("status")
        if status:
            allowed_statuses = {choice for choice, _ in CommitteeMembership.Status.choices}
            status = status.strip().upper()
            if status not in allowed_statuses:
                return Response({"detail": "Invalid membership status."}, status=400)
            memberships = memberships.filter(status=status)

        position_code = request.query_params.get("position_code")
        if position_code:
            memberships = memberships.filter(position__code=position_code.strip().upper())

        role_code = request.query_params.get("role_code")
        if role_code:
            if role_code.strip().upper() not in {"ADMIN", "DEPUTY_ADMIN", "MEMBER"}:
                return Response({"detail": "Invalid role_code."}, status=400)
            memberships = memberships.filter(
                role_assignments__revoked_at__isnull=True,
                role_assignments__role__is_active=True,
                role_assignments__role__code=role_code.strip().upper(),
            ).distinct()

        user_id = request.query_params.get("user_id")
        if user_id:
            try:
                user_id = int(user_id)
            except (TypeError, ValueError):
                return Response({"detail": "user_id must be an integer."}, status=400)
            memberships = memberships.filter(user_id=user_id)

        ordering = request.query_params.get("ordering", "-joined_at")
        allowed_ordering = {
            "joined_at": ("joined_at", "pk"),
            "-joined_at": ("-joined_at", "-pk"),
            "membership_id": ("pk",),
            "-membership_id": ("-pk",),
        }
        if ordering not in allowed_ordering:
            return Response({"detail": "Invalid ordering."}, status=400)
        memberships = memberships.order_by(*allowed_ordering[ordering])

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(memberships, request, view=self)
        results = []
        for membership in page:
            active_roles = [
                role_code
                for role_code in membership.role_assignments.all()
                if role_code.revoked_at is None and role_code.role.is_active
            ]
            role = active_roles[0].role.code if len(active_roles) == 1 else None
            results.append({
                "membership_id": membership.pk,
                "user_id": membership.user_id,
                "position": {
                    "code": membership.position.code,
                    "name_ar": membership.position.name_ar,
                    "name_en": membership.position.name_en,
                },
                "membership_status": membership.status,
                "role": role,
                "joined_at": membership.joined_at,
                "ended_at": membership.ended_at,
            })
        return paginator.get_paginated_response(results)


class MemberAccountActionView(APIView):
    permission_classes = [IsAuthenticated, HasIAMPermission]

    ACTION_PERMISSIONS = {
        "activate": "iam.accounts.activate",
        "deactivate": "iam.accounts.deactivate",
        "reset-password": "iam.passwords.reset",
        "revoke-sessions": "iam.sessions.revoke_all",
    }

    def get_required_permission(self, request):
        return self.ACTION_PERMISSIONS.get(self.kwargs.get("action"))

    def post(self, request, user_id, action):
        if action not in self.ACTION_PERMISSIONS:
            return Response({"detail": "Unknown account action."}, status=404)

        try:
            membership = (
                CommitteeMembership.objects.select_related("user", "position")
                .get(user_id=user_id)
            )
        except CommitteeMembership.DoesNotExist:
            return Response({"detail": "Committee member not found."}, status=404)

        if membership.user.is_platform_super_admin:
            return Response({"detail": "Platform Super Admin is outside committee account management."}, status=404)

        target_is_admin = membership.role_assignments.filter(
            revoked_at__isnull=True, role__code="ADMIN", role__is_active=True
        ).exists()
        if target_is_admin and not request.user.is_platform_super_admin:
            return Response(
                {"detail": "Only Platform Super Admin can manage an ADMIN account."},
                status=403,
            )

        if user_id == request.user.pk and action in {"deactivate", "reset-password", "revoke-sessions"}:
            return Response(
                {"detail": "Use the self-service security flow for your own account."},
                status=400,
            )

        end_details = None
        if action == "deactivate":
            allowed_reasons = {
                "RESIGNATION",
                "TERM_END",
                "ADMINISTRATIVE_DECISION",
                "REMOVAL",
                "VOLUNTARY_WITHDRAWAL",
                "INACTIVITY",
                "OTHER",
            }
            reason = request.data.get("end_reason")
            if not isinstance(reason, str) or reason.strip().upper() not in allowed_reasons:
                return Response(
                    {"detail": "A valid end_reason is required."},
                    status=400,
                )
            reason = reason.strip().upper()
            decision_number = request.data.get("end_decision_number", "")
            approving_authority = request.data.get("end_approved_authority", "")
            notes = request.data.get("end_notes", "")
            if not all(isinstance(value, str) for value in [decision_number, approving_authority, notes]):
                return Response(
                    {"detail": "End decision number, approving authority, and notes must be text."},
                    status=400,
                )
            decision_number = decision_number.strip()
            approving_authority = approving_authority.strip()
            notes = notes.strip()
            if len(decision_number) > 100 or len(approving_authority) > 200:
                return Response({"detail": "End decision details exceed the allowed length."}, status=400)
            if reason == "OTHER" and not notes:
                return Response(
                    {"detail": "Notes are required when end_reason is OTHER."},
                    status=400,
                )
            approved_by_id = request.data.get("end_approved_by_id")
            approved_by = None
            if approved_by_id not in (None, ""):
                try:
                    approved_by = User.objects.get(pk=int(approved_by_id))
                except (TypeError, ValueError, User.DoesNotExist):
                    return Response(
                        {"detail": "The approving user does not exist."},
                        status=400,
                    )
            end_details = {
                "end_reason": reason,
                "end_decision_number": decision_number,
                "end_approved_by": approved_by,
                "end_approved_authority": approving_authority,
                "end_notes": notes,
            }

        if action == "reset-password":
            # Keep the credential reset and its audit record in one transaction.
            with transaction.atomic():
                _, temporary_password = reset_user_password_with_temporary_password(
                    membership.user
                )
                record_event(
                    event_code="iam.account.password_reset",
                    actor=request.user,
                    target_type="account",
                    target_id=membership.user_id,
                    request=request,
                    metadata={"username": membership.user.username},
                )
            return no_store(
                Response(
                    {
                        "user_id": user_id,
                        "temporary_password": temporary_password,
                        "must_change_password": True,
                    }
                )
            )

        if action == "revoke-sessions":
            # Session invalidation and its audit record must succeed or fail together.
            with transaction.atomic():
                user = revoke_all_sessions(membership.user)
                record_event(
                    event_code="iam.account.sessions_revoked",
                    actor=request.user,
                    target_type="account",
                    target_id=user.pk,
                    request=request,
                    metadata={"username": user.username, "session_version": user.session_version},
                )
            return Response(
                {"user_id": user.pk, "session_version": user.session_version}
            )

        with transaction.atomic():
            locked_membership = (
                CommitteeMembership.objects.select_for_update()
                .select_related("user")
                .get(pk=membership.pk)
            )
            locked_user = User.objects.select_for_update().get(
                pk=locked_membership.user_id
            )

            if action == "deactivate":
                is_admin = locked_membership.role_assignments.filter(
                    revoked_at__isnull=True, role__code="ADMIN", role__is_active=True
                ).exists()
                if is_admin:
                    # Lock the same shared position rows used by ADMIN creation.
                    # This serializes concurrent deactivations across different users.
                    if not lock_admin_position_rows():
                        return Response(
                            {"detail": "The three ADMIN positions are not fully configured."},
                            status=409,
                        )

                    another_active_admin = (
                        CommitteeMembership.objects.filter(
                            status=CommitteeMembership.Status.ACTIVE,
                            user__is_active=True,
                            role_assignments__revoked_at__isnull=True,
                            role_assignments__role__code="ADMIN",
                            role_assignments__role__is_active=True,
                        )
                        .exclude(pk=locked_membership.pk)
                        .exists()
                    )
                    if not another_active_admin:
                        return Response(
                            {"detail": "The last active ADMIN account cannot be deactivated."},
                            status=409,
                        )

                locked_user.is_active = False
                locked_user.session_version += 1
                locked_user.save(update_fields=["is_active", "session_version"])
                locked_membership.status = CommitteeMembership.Status.INACTIVE
                locked_membership.ended_at = timezone.now()
                locked_membership.end_reason = end_details["end_reason"]
                locked_membership.end_decision_number = end_details["end_decision_number"]
                locked_membership.end_approved_by = end_details["end_approved_by"]
                locked_membership.end_approved_authority = end_details["end_approved_authority"]
                locked_membership.end_notes = end_details["end_notes"]
                locked_membership.ended_by = request.user
                locked_membership.save(update_fields=[
                    "status",
                    "ended_at",
                    "end_reason",
                    "end_decision_number",
                    "end_approved_by",
                    "end_approved_authority",
                    "end_notes",
                    "ended_by",
                    "updated_at",
                ])
                record_event(
                    event_code="iam.account.deactivated",
                    actor=request.user,
                    target_type="account",
                    target_id=locked_user.pk,
                    request=request,
                    metadata={
                        "username": locked_user.username,
                        "membership_end": {
                            "reason": locked_membership.end_reason,
                            "decision_number": locked_membership.end_decision_number,
                            "approved_by_id": locked_membership.end_approved_by_id,
                            "approved_authority": locked_membership.end_approved_authority,
                            "notes": locked_membership.end_notes,
                            "ended_at": locked_membership.ended_at.isoformat(),
                        },
                    },
                )
                return Response(
                    {
                        "user_id": user_id,
                        "account_is_active": False,
                        "membership_status": locked_membership.status,
                        "session_version": locked_user.session_version,
                    }
                )

            locked_user.is_active = True
            locked_user.session_version += 1
            locked_user.save(update_fields=["is_active", "session_version"])
            # Refresh the related account object used by CommitteeMembership.save().
            # This keeps derived leadership-seat occupancy in sync on reactivation.
            locked_membership.user = locked_user
            locked_membership.status = CommitteeMembership.Status.ACTIVE
            locked_membership.ended_at = None
            locked_membership.end_reason = None
            locked_membership.end_decision_number = ""
            locked_membership.end_approved_by = None
            locked_membership.end_approved_authority = ""
            locked_membership.end_notes = ""
            locked_membership.ended_by = None
            locked_membership.save(update_fields=[
                "status",
                "ended_at",
                "end_reason",
                "end_decision_number",
                "end_approved_by",
                "end_approved_authority",
                "end_notes",
                "ended_by",
                "updated_at",
            ])
            record_event(
                event_code="iam.account.activated",
                actor=request.user,
                target_type="account",
                target_id=locked_user.pk,
                request=request,
                metadata={"username": locked_user.username},
            )
            return Response(
                {
                    "user_id": user_id,
                    "account_is_active": True,
                    "membership_status": locked_membership.status,
                    "session_version": locked_user.session_version,
                }
            )


class MemberRoleChangeView(APIView):
    permission_classes = [IsAuthenticated, HasIAMPermission]
    required_permission = "iam.roles.assign"

    def post(self, request, user_id):
        role_code = request.data.get("role_code")
        if not isinstance(role_code, str):
            return Response({"detail": "role_code is required."}, status=400)
        role_code = role_code.strip().upper()
        if role_code not in POSITION_ROLE_MAP.values():
            return Response({"detail": "Unknown committee role."}, status=400)

        if user_id == request.user.pk and not request.user.is_platform_super_admin:
            return Response({"detail": "You cannot change your own committee role."}, status=403)

        try:
            with transaction.atomic():
                membership = (
                    CommitteeMembership.objects.select_for_update()
                    .select_related("user", "position")
                    .get(user_id=user_id)
                )
                if membership.user.is_platform_super_admin:
                    return Response(
                        {"detail": "Platform Super Admin is outside committee role assignment."},
                        status=404,
                    )
                if membership.status == CommitteeMembership.Status.INACTIVE:
                    return Response(
                        {"detail": "An inactive membership cannot receive a role change."},
                        status=409,
                    )

                active_assignments = list(
                    MembershipRole.objects.select_for_update()
                    .select_related("role")
                    .filter(membership=membership, revoked_at__isnull=True)
                    .order_by("pk")
                )
                if len(active_assignments) != 1:
                    return Response(
                        {"detail": "The membership must have exactly one active role before it can be changed."},
                        status=409,
                    )

                current_assignment = active_assignments[0]
                old_role_code = current_assignment.role.code
                if old_role_code == "ADMIN" and not request.user.is_platform_super_admin:
                    return Response(
                        {"detail": "Only Platform Super Admin can change an ADMIN membership role."},
                        status=403,
                    )
                if role_code == "ADMIN" and not request.user.is_platform_super_admin:
                    return Response(
                        {"detail": "Only Platform Super Admin can assign the ADMIN role."},
                        status=403,
                    )
                if old_role_code == role_code:
                    return Response(
                        {"detail": "The member already has this role."},
                        status=400,
                    )

                role = Role.objects.filter(code=role_code, is_active=True).first()
                if role is None:
                    return Response({"detail": "The selected role is unavailable."}, status=400)

                if role_code == "ADMIN":
                    if membership.status != CommitteeMembership.Status.ACTIVE:
                        return Response(
                            {"detail": "Only an active membership can be assigned the ADMIN role."},
                            status=409,
                        )
                    if not lock_admin_position_rows():
                        return Response(
                            {"detail": "The three ADMIN positions are not fully configured."},
                            status=409,
                        )
                    active_admin_count = (
                        CommitteeMembership.objects.filter(
                            status=CommitteeMembership.Status.ACTIVE,
                            user__is_active=True,
                            role_assignments__revoked_at__isnull=True,
                            role_assignments__role__code="ADMIN",
                            role_assignments__role__is_active=True,
                        )
                        .exclude(pk=membership.pk)
                        .distinct()
                        .count()
                    )
                    if active_admin_count >= len(ADMIN_POSITION_CODES):
                        return Response(
                            {"detail": "All three ADMIN positions are already occupied."},
                            status=409,
                        )

                now = timezone.now()
                current_assignment.revoked_at = now
                current_assignment.revoked_by = request.user
                current_assignment.save(update_fields=["revoked_at", "revoked_by"])

                new_assignment = MembershipRole.objects.create(
                    membership=membership,
                    role=role,
                    assigned_by=request.user,
                )

                active_grants = list(
                    MembershipPermissionGrant.objects.select_for_update()
                    .select_related("permission")
                    .filter(membership=membership, revoked_at__isnull=True)
                    .order_by("pk")
                )
                revoked_permissions = []
                for grant in active_grants:
                    grant.revoked_at = now
                    grant.revoked_by = request.user
                    grant.save(update_fields=["revoked_at", "revoked_by"])
                    revoked_permissions.append(grant.permission.code)
                    record_event(
                        event_code="iam.permission_grant.revoked",
                        actor=request.user,
                        target_type="membership_permission_grant",
                        target_id=grant.pk,
                        request=request,
                        metadata={
                            "membership_id": membership.pk,
                            "username": membership.user.username,
                            "permission_code": grant.permission.code,
                            "old_effect": grant.effect,
                            "reason": grant.reason,
                            "revocation_reason": "role_changed",
                            "old_role_code": old_role_code,
                            "new_role_code": role_code,
                        },
                    )

                record_event(
                    event_code="iam.membership.role_changed",
                    actor=request.user,
                    target_type="committee_membership",
                    target_id=membership.pk,
                    request=request,
                    metadata={
                        "user_id": membership.user_id,
                        "username": membership.user.username,
                        "old_role_code": old_role_code,
                        "new_role_code": role_code,
                        "revoked_individual_grants_count": len(revoked_permissions),
                        "revoked_permission_codes": revoked_permissions,
                        "position_code": membership.position.code,
                    },
                )

        except CommitteeMembership.DoesNotExist:
            return Response({"detail": "Committee member not found."}, status=404)
        except IntegrityError:
            return Response(
                {"detail": "The role change conflicts with an existing assignment."},
                status=409,
            )

        membership.refresh_from_db()
        return Response({
            "member": serialize_membership(membership),
            "previous_role": old_role_code,
            "current_role": role_code,
            "revoked_individual_grants_count": len(revoked_permissions),
            "assignment_id": new_assignment.pk,
        })


class OrganizationalPositionsView(APIView):
    permission_classes = [IsAuthenticated, HasIAMPermission]
    required_permission = "iam.positions.view"

    def get(self, request):
        positions = OrganizationalPosition.objects.filter(is_active=True).order_by(
            "sort_order", "code"
        )
        return Response(
            {
                "results": [
                    {
                        "code": item.code,
                        "name_ar": item.name_ar,
                        "name_en": item.name_en,
                    }
                    for item in positions
                ]
            }
        )
