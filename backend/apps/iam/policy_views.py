from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.auditlog.services import record_event
from apps.iam.authorization import has_iam_permission
from apps.iam.catalog import NEVER_GRANTABLE, validate_permission_codes
from apps.iam.models import (
    CommitteeMembership,
    MembershipPermissionGrant,
    Permission,
    Role,
    RolePermission,
)
from apps.iam.policy import (
    MANDATORY_PERMISSIONS,
    ROLE_BASELINES,
    ROLE_PERMISSION_ENVELOPES,
)


PLATFORM_ONLY_PERMISSIONS = frozenset({
    "foundation.security.manage",
    "auditlog.configuration.manage",
})


def _active_roles(membership):
    return tuple(
        membership.role_assignments.filter(
            revoked_at__isnull=True,
            role__is_active=True,
        ).values_list("role__code", flat=True)
    )


def _is_committee_admin(user):
    if user.is_platform_super_admin:
        return True
    membership = CommitteeMembership.objects.filter(
        user=user,
        status=CommitteeMembership.Status.ACTIVE,
        user__is_active=True,
    ).first()
    return membership is not None and _active_roles(membership) == ("ADMIN",)


def _can_manage_role_customization(user, role_code):
    if user.is_platform_super_admin:
        return True
    return (
        role_code in {"DEPUTY_ADMIN", "MEMBER"}
        and _is_committee_admin(user)
        and has_iam_permission(user, "iam.roles.assign")
    )


def _can_manage_member_grant(user, membership):
    if user.is_platform_super_admin:
        return True
    if not _is_committee_admin(user):
        return False
    if membership.user_id == user.pk:
        return False
    target_roles = _active_roles(membership)
    return (
        len(target_roles) == 1
        and target_roles[0] != "ADMIN"
        and has_iam_permission(user, "iam.permissions.grant")
    )


def _parse_expiry(value):
    if value in (None, ""):
        return None, None
    if not isinstance(value, str):
        return None, "expires_at must be an ISO-8601 datetime or null."
    parsed = parse_datetime(value)
    if parsed is None or timezone.is_naive(parsed):
        return None, "expires_at must include a timezone offset."
    if parsed <= timezone.now():
        return None, "expires_at must be in the future."
    return parsed, None


def _validate_effect(permission_code, effect, role_code, *, role_customization=False):
    try:
        validate_permission_codes([permission_code])
    except ValueError as exc:
        return str(exc)
    if effect not in {"ALLOW", "DENY"}:
        return "effect must be ALLOW or DENY."
    if permission_code in NEVER_GRANTABLE or permission_code in PLATFORM_ONLY_PERMISSIONS:
        return "This permission is structurally restricted."
    if permission_code in MANDATORY_PERMISSIONS and effect == "DENY":
        return "Mandatory self-service permissions cannot be denied."
    if role_code not in ROLE_PERMISSION_ENVELOPES:
        return "Unknown committee role."
    if permission_code not in ROLE_PERMISSION_ENVELOPES[role_code]:
        if not (not role_customization and permission_code == "reports.export" and role_code == "ADMIN"):
            return "Permission is outside the role's code-defined envelope."
    if role_customization and effect == "DENY" and permission_code not in ROLE_BASELINES[role_code]:
        return "DENY may only disable an optional baseline permission."
    return None


class RoleCustomizationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, role_code):
        role = get_object_or_404(Role, code=role_code, is_active=True)
        if not has_iam_permission(request.user, "iam.roles.view") and not request.user.is_platform_super_admin:
            return Response({"detail": "You cannot view role permissions."}, status=403)
        rows = RolePermission.objects.filter(role=role).select_related("permission").order_by("permission__code")
        return Response({
            "role": role.code,
            "baseline": sorted(ROLE_BASELINES.get(role.code, ())),
            "envelope": sorted(ROLE_PERMISSION_ENVELOPES.get(role.code, ())),
            "customizations": [
                {
                    "permission_code": row.permission.code,
                    "effect": row.effect,
                    "reason": row.reason,
                    "created_at": row.created_at,
                    "updated_at": row.updated_at,
                }
                for row in rows
            ],
        })


class RoleCustomizationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, role_code, permission_code):
        if not _can_manage_role_customization(request.user, role_code):
            return Response({"detail": "You cannot manage customizations for this role."}, status=403)
        role = get_object_or_404(Role, code=role_code, is_active=True)
        permission = get_object_or_404(Permission, code=permission_code, is_active=True)
        effect = request.data.get("effect")
        reason = request.data.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            return Response({"detail": "A non-empty reason is required."}, status=400)
        error = _validate_effect(permission_code, effect, role_code, role_customization=True)
        if error:
            return Response({"detail": error}, status=400)

        try:
            with transaction.atomic():
                customization = (
                    RolePermission.objects.select_for_update()
                    .filter(role=role, permission=permission)
                    .first()
                )
                old_effect = customization.effect if customization else None
                old_reason = customization.reason if customization else None
                if customization is None:
                    customization = RolePermission.objects.create(
                        role=role,
                        permission=permission,
                        effect=effect,
                        reason=reason.strip(),
                        created_by=request.user,
                        updated_by=request.user,
                    )
                    action = "created"
                else:
                    customization.effect = effect
                    customization.reason = reason.strip()
                    customization.updated_by = request.user
                    customization.save(update_fields=["effect", "reason", "updated_by", "updated_at"])
                    action = "updated"
                record_event(
                    event_code="iam.role_permission.changed",
                    actor=request.user,
                    target_type="role_permission",
                    target_id=customization.pk,
                    request=request,
                    metadata={
                        "role_code": role.code,
                        "permission_code": permission.code,
                        "action": action,
                        "old_effect": old_effect,
                        "new_effect": effect,
                        "old_reason": old_reason,
                        "new_reason": reason.strip(),
                    },
                )
        except IntegrityError:
            return Response({"detail": "The role customization conflicts with an existing record."}, status=409)
        return Response({
            "role": role.code,
            "permission_code": permission.code,
            "effect": customization.effect,
            "reason": customization.reason,
        })

    def delete(self, request, role_code, permission_code):
        if not _can_manage_role_customization(request.user, role_code):
            return Response({"detail": "You cannot manage customizations for this role."}, status=403)
        role = get_object_or_404(Role, code=role_code, is_active=True)
        permission = get_object_or_404(Permission, code=permission_code, is_active=True)
        with transaction.atomic():
            customization = get_object_or_404(
                RolePermission.objects.select_for_update(),
                role=role,
                permission=permission,
            )
            record_event(
                event_code="iam.role_permission.removed",
                actor=request.user,
                target_type="role_permission",
                target_id=customization.pk,
                request=request,
                metadata={
                    "role_code": role.code,
                    "permission_code": permission.code,
                    "old_effect": customization.effect,
                    "reason": customization.reason,
                    "restores_baseline": True,
                },
            )
            customization.delete()
        return Response(status=204)


class MembershipPermissionGrantListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, membership_id):
        membership = get_object_or_404(
            CommitteeMembership.objects.select_related("user", "position"),
            pk=membership_id,
        )
        if not request.user.is_platform_super_admin and not has_iam_permission(
            request.user, "iam.permissions.view"
        ):
            return Response({"detail": "You cannot view member permission grants."}, status=403)
        rows = membership.permission_grants.select_related("permission").order_by("-granted_at")
        return Response({
            "membership_id": membership.pk,
            "grants": [
                {
                    "id": row.pk,
                    "permission_code": row.permission.code,
                    "effect": row.effect,
                    "reason": row.reason,
                    "granted_at": row.granted_at,
                    "expires_at": row.expires_at,
                    "revoked_at": row.revoked_at,
                }
                for row in rows
            ],
        })

    def post(self, request, membership_id):
        membership = get_object_or_404(
            CommitteeMembership.objects.select_related("user", "position"),
            pk=membership_id,
        )
        if membership.status != CommitteeMembership.Status.ACTIVE or not membership.user.is_active:
            return Response(
                {"detail": "New permission grants require an active membership and active account."},
                status=409,
            )
        if not _can_manage_member_grant(request.user, membership):
            return Response({"detail": "You cannot manage grants for this membership."}, status=403)
        permission_code = request.data.get("permission_code")
        effect = request.data.get("effect")
        reason = request.data.get("reason")
        if not isinstance(permission_code, str) or not isinstance(reason, str) or not reason.strip():
            return Response({"detail": "permission_code and a non-empty reason are required."}, status=400)
        roles = _active_roles(membership)
        if len(roles) != 1:
            return Response({"detail": "The membership must have exactly one active role."}, status=409)
        role_code = roles[0]
        error = _validate_effect(permission_code, effect, role_code)
        if error:
            return Response({"detail": error}, status=400)
        expires_at, expiry_error = _parse_expiry(request.data.get("expires_at"))
        if expiry_error:
            return Response({"detail": expiry_error}, status=400)
        permission = get_object_or_404(Permission, code=permission_code, is_active=True)

        try:
            with transaction.atomic():
                current = (
                    MembershipPermissionGrant.objects.select_for_update()
                    .filter(membership=membership, permission=permission, revoked_at__isnull=True)
                    .first()
                )
                old_effect = current.effect if current else None
                old_reason = current.reason if current else None
                if current is not None:
                    current.revoked_at = timezone.now()
                    current.revoked_by = request.user
                    current.save(update_fields=["revoked_at", "revoked_by"])
                grant = MembershipPermissionGrant.objects.create(
                    membership=membership,
                    permission=permission,
                    effect=effect,
                    reason=reason.strip(),
                    granted_by=request.user,
                    expires_at=expires_at,
                )
                record_event(
                    event_code="iam.permission_grant.changed",
                    actor=request.user,
                    target_type="membership_permission_grant",
                    target_id=grant.pk,
                    request=request,
                    metadata={
                        "membership_id": membership.pk,
                        "permission_code": permission.code,
                        "old_effect": old_effect,
                        "new_effect": effect,
                        "old_reason": old_reason,
                        "new_reason": reason.strip(),
                        "expires_at": expires_at.isoformat() if expires_at else None,
                    },
                )
        except IntegrityError:
            return Response({"detail": "The permission grant conflicts with an existing active grant."}, status=409)
        return Response({
            "id": grant.pk,
            "membership_id": membership.pk,
            "permission_code": permission.code,
            "effect": grant.effect,
            "reason": grant.reason,
            "expires_at": grant.expires_at,
        }, status=201)


class MembershipPermissionGrantDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, membership_id, grant_id):
        membership = get_object_or_404(CommitteeMembership, pk=membership_id)
        if not _can_manage_member_grant(request.user, membership):
            return Response({"detail": "You cannot manage grants for this membership."}, status=403)
        with transaction.atomic():
            grant = get_object_or_404(
                MembershipPermissionGrant.objects.select_for_update(),
                pk=grant_id,
                membership=membership,
                revoked_at__isnull=True,
            )
            grant.revoked_at = timezone.now()
            grant.revoked_by = request.user
            grant.save(update_fields=["revoked_at", "revoked_by"])
            record_event(
                event_code="iam.permission_grant.revoked",
                actor=request.user,
                target_type="membership_permission_grant",
                target_id=grant.pk,
                request=request,
                metadata={
                    "membership_id": membership.pk,
                    "permission_code": grant.permission.code,
                    "old_effect": grant.effect,
                    "reason": grant.reason,
                },
            )
        return Response(status=204)
