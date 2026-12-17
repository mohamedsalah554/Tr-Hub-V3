"""Pure-Python IAM permission resolution.

This module evaluates role baselines and direct grants only. Resource ownership,
assignment, audience, confidentiality, and request authentication remain mandatory
checks at the API/object-permission layer.
"""
from datetime import datetime, timezone

from apps.iam.catalog import NEVER_GRANTABLE, PERMISSIONS, validate_permission_codes

ACTIVE_MEMBERSHIP_STATUSES = frozenset({"ACTIVE"})
SELF_SERVICE_PERMISSIONS = frozenset({
    "iam.access.view_own",
    "iam.passwords.change_own",
    "members.profile.view_own",
    "members.profile.update_own",
})
DEPUTY_AUDIT_PERMISSIONS = frozenset({"auditlog.operational_events.view"})

# Preserve the exact approved compatibility restriction set. Do not infer
# additional restrictions from module prefixes or sensitivity flags: those
# would silently change the approved member-specific grant policy.
MEMBER_NON_GRANTABLE = frozenset({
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


def _admin_baseline():
    # ADMIN manages committee operations, but does not control platform
    # security configuration. Report export remains explicit-grant only.
    platform_only = {"foundation.security.manage", "auditlog.configuration.manage"}
    return frozenset(PERMISSIONS) - NEVER_GRANTABLE - platform_only - {"reports.export"}


def _deputy_admin_baseline():
    # Preserve the previously approved DEPUTY_ADMIN baseline exactly.
    # Do not infer Deputy access from the full catalog: new catalog entries
    # must not silently become permissions for this role.
    return frozenset({
        "foundation.settings.view",
        "foundation.references.view",
        "iam.accounts.view",
        "iam.memberships.view",
        "iam.roles.view",
        "iam.permissions.view",
        "iam.access.view_own",
        "iam.passwords.change_own",
        "members.records.view",
        "members.records.create",
        "members.records.update",
        "members.profile.view_own",
        "members.profile.update_own",
        "planning.annual_plans.view",
        "planning.annual_plans.manage",
        "planning.period_plans.view",
        "planning.period_plans.manage",
        "planning.projects.view",
        "planning.projects.manage",
        "planning.tasks.view_assigned",
        "planning.tasks.manage_assigned",
        "training.programs.view",
        "training.programs.manage",
        "training.registrations.view",
        "training.registrations.manage",
        "training.attendance.view",
        "training.attendance.manage",
        "training.certificates.view",
        "training.certificates.manage",
        "surveys.forms.view",
        "surveys.forms.manage",
        "surveys.responses.submit",
        "surveys.responses.view_own",
        "surveys.responses.view",
        "trainers.records.view",
        "trainers.records.create",
        "trainers.records.update",
        "trainers.assignments.manage",
        "trainers.evaluations.view",
        "trainers.evaluations.manage",
        "evaluation.forms.view",
        "evaluation.forms.manage",
        "evaluation.assignments.view",
        "evaluation.assignments.manage",
        "evaluation.responses.submit_assigned",
        "evaluation.responses.view_assigned",
        "evaluation.annual_review.view",
        "auditlog.operational_events.view",
    })


ROLE_BASELINES = {
    "ADMIN": _admin_baseline(),
    "DEPUTY_ADMIN": _deputy_admin_baseline(),
    # Approved MEMBER baseline: self-service, intended survey participation,
    # and assigned evaluation-task participation. Record/audience scope is
    # still mandatory at the API/object-permission layer.
    "MEMBER": frozenset({
        "iam.access.view_own",
        "iam.passwords.change_own",
        "members.profile.view_own",
        "members.profile.update_own",
        "surveys.forms.view",
        "surveys.responses.submit",
        "surveys.responses.view_own",
        "evaluation.assignments.view",
        "evaluation.responses.submit_assigned",
    }),
}


def resolve_permissions(
    *,
    is_authenticated,
    is_active,
    membership_status=None,
    roles=(),
    grants=(),
    now=None,
    is_platform_super_admin=False,
):
    """Return effective permission codes for one account.

    grants items are membership-level mappings with: code, effect
    ('ALLOW'/'DENY'), optional expires_at and revoked_at. Explicit grants may
    add non-restricted permissions to any committee membership; reports.export
    remains ADMIN-only and requires an explicit grant for committee accounts.
    Platform Super Admin is resolved separately through the explicit
    is_platform_super_admin flag and is never represented as a committee role.
    """
    if not is_authenticated or not is_active:
        return frozenset()

    # Platform Super Admin is a separate platform-level principal, not a
    # committee role or membership. It receives the full catalog except
    # permissions that are structurally impossible (for example audit deletion).
    if is_platform_super_admin:
        return frozenset(PERMISSIONS) - NEVER_GRANTABLE

    effective = set(SELF_SERVICE_PERMISSIONS)
    if membership_status not in ACTIVE_MEMBERSHIP_STATUSES:
        return frozenset(effective)

    role_set = set(roles)
    unknown_roles = role_set - set(ROLE_BASELINES)
    if unknown_roles:
        raise ValueError(f"Unknown IAM role(s): {', '.join(sorted(unknown_roles))}")

    for role in role_set:
        effective.update(ROLE_BASELINES[role])

    current_time = now or datetime.now(timezone.utc)
    validated_grants = []
    for grant in grants:
        code = grant.get("code")
        validate_permission_codes([code])
        if code in NEVER_GRANTABLE:
            raise ValueError(f"Permission can never be granted: {code}")
        if (
            code in MEMBER_NON_GRANTABLE
            and grant.get("effect") == "ALLOW"
            and not (code == "reports.export" and "ADMIN" in set(roles))
        ):
            raise ValueError(f"Permission cannot be granted by this membership: {code}")
        effect = grant.get("effect")
        if effect not in {"ALLOW", "DENY"}:
            raise ValueError(f"Invalid grant effect for {code}: {effect!r}")
        if grant.get("revoked_at") is not None:
            continue
        expires_at = grant.get("expires_at")
        if expires_at is not None and expires_at <= current_time:
            continue
        validated_grants.append((code, effect))

    # Individual grants are attached to a membership, so they may add
    # explicitly assigned operational permissions regardless of its role.
    # Privileged actions remain restricted; reports.export is ADMIN-only.
    for code, effect in validated_grants:
        if effect == "ALLOW" and code not in MEMBER_NON_GRANTABLE:
            if code != "reports.export" or "ADMIN" in role_set:
                effective.add(code)

    # Explicit DENY always wins over any role-derived or direct ALLOW.
    for code, effect in validated_grants:
        if effect == "DENY":
            effective.discard(code)

    # Re-apply non-bypassable restrictions after all grants.
    effective.difference_update(NEVER_GRANTABLE)
    effective.discard("reports.export")
    if "ADMIN" in role_set and any(
        code == "reports.export" and effect == "ALLOW"
        for code, effect in validated_grants
    ) and not any(
        code == "reports.export" and effect == "DENY"
        for code, effect in validated_grants
    ):
        effective.add("reports.export")

    return frozenset(effective)


def has_permission(
    permission_code,
    *,
    permissions,
    scope_allowed,
):
    """Check action permission plus a caller-supplied record-scope decision."""
    # Preserve the legacy hard-deny contract for reserved codes that are
    # intentionally outside the public permission catalog.
    if permission_code in NEVER_GRANTABLE:
        return False
    validate_permission_codes([permission_code])
    return permission_code in permissions and bool(scope_allowed)
