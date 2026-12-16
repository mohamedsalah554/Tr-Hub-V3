"""Backward-compatible IAM permission API.

The canonical policy engine lives in :mod:`apps.iam.policy`. Keep this
module as a compatibility facade for existing callers while routing every
decision through the canonical resolver. Do not add independent policy rules
here.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping

from apps.iam.catalog import PERMISSIONS, NEVER_GRANTABLE, permission_codes
from apps.iam.policy import ROLE_BASELINES, resolve_permissions

ADMIN = "ADMIN"
DEPUTY_ADMIN = "DEPUTY_ADMIN"
MEMBER = "MEMBER"

PERMISSION_CODES = frozenset(permission_codes())
HARD_DENIED_PERMISSIONS = NEVER_GRANTABLE
ADMIN_PERMISSIONS = ROLE_BASELINES[ADMIN]
DEPUTY_ADMIN_PERMISSIONS = ROLE_BASELINES[DEPUTY_ADMIN]
MEMBER_BASE_PERMISSIONS = ROLE_BASELINES[MEMBER]
ROLE_PERMISSIONS = ROLE_BASELINES

# Compatibility export only. The canonical resolver owns grant restrictions.
ADMIN_ONLY_RESTRICTED = frozenset({
    "iam.accounts.create",
    "iam.accounts.update",
    "iam.accounts.activate",
    "iam.accounts.deactivate",
    "iam.memberships.manage",
    "iam.positions.assign",
    "iam.roles.assign",
    "iam.permissions.grant",
    "iam.sessions.revoke_all",
    "iam.passwords.reset",
    "foundation.security.manage",
    "auditlog.configuration.manage",
    "auditlog.records.view",
    "evaluation.annual_review.finalize",
    "evaluation.annual_review.reopen",
    "reports.export",
})


def is_known_permission(permission_code: str) -> bool:
    """Return whether a code belongs to the approved permission catalog."""
    return permission_code in PERMISSION_CODES


def has_permission(
    permission_code: str,
    roles: Iterable[str] = (),
    member_grants: Mapping[str, str] | None = None,
    *,
    account_is_active: bool = True,
    membership_is_active: bool = True,
    is_platform_super_admin: bool = False,
    explicitly_approved_report_export: bool = False,
) -> bool:
    """Compatibility wrapper around the single canonical permission resolver.

    This checks action permission only. Callers must additionally enforce
    record ownership, assignment, audience, and confidentiality scope.
    """
    if (
        not account_is_active
        or (not membership_is_active and not is_platform_super_admin)
        or permission_code in HARD_DENIED_PERMISSIONS
        or not is_known_permission(permission_code)
    ):
        return False

    if is_platform_super_admin:
        effective = resolve_permissions(
            is_authenticated=True,
            is_active=True,
            is_platform_super_admin=True,
        )
        return permission_code in effective

    grants = [
        {"code": code, "effect": effect}
        for code, effect in (member_grants or {}).items()
        if code != "reports.export"
        or effect != "ALLOW"
        or explicitly_approved_report_export
    ]
    if explicitly_approved_report_export:
        grants.append({"code": "reports.export", "effect": "ALLOW"})

    try:
        effective = resolve_permissions(
            is_authenticated=True,
            is_active=True,
            membership_status="ACTIVE",
            roles=tuple(roles),
            grants=grants,
        )
    except (TypeError, ValueError):
        return False

    return permission_code in effective
