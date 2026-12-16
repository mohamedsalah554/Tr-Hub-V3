"""Database-backed bridge from persisted IAM assignments to the canonical policy engine."""

from apps.iam.models import CommitteeMembership
from apps.iam.policy import resolve_permissions


def get_user_iam_context(user):
    """Return (membership, effective_permissions) using current database state."""
    if not getattr(user, "is_authenticated", False) or not user.is_active:
        return None, frozenset()

    if user.is_platform_super_admin:
        # Platform Super Admin is intentionally not a committee identity.
        return None, frozenset()

    membership = (
        CommitteeMembership.objects.filter(user_id=user.pk)
        .select_related("user", "position")
        .first()
    )
    if membership is None:
        return None, resolve_permissions(
            is_authenticated=True,
            is_active=True,
            membership_status=None,
        )

    roles = tuple(
        membership.role_assignments.filter(
            revoked_at__isnull=True, role__is_active=True
        ).values_list("role__code", flat=True)
    )
    grants = [
        {
            "code": grant["permission__code"],
            "effect": grant["effect"],
            "expires_at": grant["expires_at"],
            "revoked_at": grant["revoked_at"],
        }
        for grant in membership.permission_grants.filter(
            revoked_at__isnull=True, permission__is_active=True
        ).values("permission__code", "effect", "expires_at", "revoked_at")
    ]
    try:
        permissions = resolve_permissions(
            is_authenticated=True,
            is_active=True,
            membership_status=membership.status,
            roles=roles,
            grants=grants,
        )
    except (TypeError, ValueError):
        # Invalid or stale persisted authorization data must fail closed.
        permissions = frozenset()
    return membership, permissions


def has_iam_permission(user, permission_code, *, require_active_membership=True):
    membership, permissions = get_user_iam_context(user)
    if require_active_membership:
        if membership is None or not membership.is_access_active:
            return False
    return permission_code in permissions
