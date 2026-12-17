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
        "iam.positions.view",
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


# Mandatory self-service access is invariant for every active committee role.
MANDATORY_PERMISSIONS = SELF_SERVICE_PERMISSIONS

# Code-defined upper bounds. These are intentionally narrower than the catalog
# and remain the final guardrail for both role customizations and member grants.
_PLATFORM_ONLY_PERMISSIONS = frozenset({
    "foundation.security.manage",
    "auditlog.configuration.manage",
})
_ADMIN_ENVELOPE = frozenset(PERMISSIONS) - NEVER_GRANTABLE - _PLATFORM_ONLY_PERMISSIONS - {"reports.export"}
_DEPUTY_FORBIDDEN = frozenset({
    "foundation.settings.manage",
    "foundation.references.manage",
    "foundation.security.manage",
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
    "auditlog.records.view",
    "auditlog.configuration.manage",
    "evaluation.annual_review.finalize",
    "evaluation.annual_review.reopen",
    "reports.export",
})
_DEPUTY_ENVELOPE = frozenset(PERMISSIONS) - NEVER_GRANTABLE - _DEPUTY_FORBIDDEN
_MEMBER_ENVELOPE = frozenset({
    *MANDATORY_PERMISSIONS,
    "members.records.view",
    "members.records.create",
    "members.records.update",
    "planning.annual_plans.view",
    "planning.period_plans.view",
    "planning.projects.view",
    "planning.tasks.view_assigned",
    "planning.tasks.manage_assigned",
    "training.programs.view",
    "training.registrations.view",
    "training.attendance.view",
    "training.attendance.manage",
    "training.certificates.view",
    "surveys.forms.view",
    "surveys.responses.submit",
    "surveys.responses.view_own",
    "trainers.records.view",
    "evaluation.assignments.view",
    "evaluation.responses.submit_assigned",
    "evaluation.responses.view_assigned",
})
ROLE_PERMISSION_ENVELOPES = {
    "ADMIN": _ADMIN_ENVELOPE,
    "DEPUTY_ADMIN": _DEPUTY_ENVELOPE,
    "MEMBER": _MEMBER_ENVELOPE,
}


def _validate_role_customizations(role, customizations):
    validated = []
    for customization in customizations:
        code = customization.get("code")
        effect = customization.get("effect")
        validate_permission_codes([code])
        if effect not in {"ALLOW", "DENY"}:
            raise ValueError(f"Invalid role customization effect for {code}: {effect!r}")
        if code not in ROLE_PERMISSION_ENVELOPES[role]:
            raise ValueError(f"Permission is outside the {role} role envelope: {code}")
        if code in MANDATORY_PERMISSIONS:
            raise ValueError(f"Mandatory permission cannot be customized: {code}")
        if effect == "DENY" and code not in ROLE_BASELINES[role]:
            raise ValueError(f"DENY is only valid for an optional baseline permission: {code}")
        if code in NEVER_GRANTABLE or code in _PLATFORM_ONLY_PERMISSIONS:
            raise ValueError(f"Permission is structurally restricted: {code}")
        validated.append((code, effect))
    return validated


def resolve_permissions(
    *,
    is_authenticated,
    is_active,
    membership_status=None,
    roles=(),
    role_customizations=(),
    grants=(),
    now=None,
    is_platform_super_admin=False,
):
    """Resolve effective permissions from baseline, role policy, and member grants.

    Role customizations are mappings with code/effect. Individual grants also
    include optional expires_at/revoked_at. Resource scope remains an additional
    mandatory API/object-permission check.
    """
    if not is_authenticated or not is_active:
        return frozenset()

    # Platform Super Admin remains a separate platform principal.
    if is_platform_super_admin:
        return frozenset(PERMISSIONS) - NEVER_GRANTABLE

    effective = set(SELF_SERVICE_PERMISSIONS)
    if membership_status not in ACTIVE_MEMBERSHIP_STATUSES:
        return frozenset(effective)

    role_set = set(roles)
    unknown_roles = role_set - set(ROLE_BASELINES)
    if unknown_roles:
        raise ValueError(f"Unknown IAM role(s): {', '.join(sorted(unknown_roles))}")
    if len(role_set) > 1:
        raise ValueError("A membership may have only one active committee role.")

    if not role_set:
        return frozenset(effective)

    role = next(iter(role_set))
    effective.update(ROLE_BASELINES[role])

    # Apply role-wide customizations within the immutable code-defined envelope.
    for code, effect in _validate_role_customizations(role, role_customizations):
        if effect == "ALLOW":
            effective.add(code)
        else:
            effective.discard(code)

    current_time = now or datetime.now(timezone.utc)
    validated_grants = []
    for grant in grants:
        # Historical/revoked grants are inert and must not affect current authorization.
        if grant.get("revoked_at") is not None:
            continue
        expires_at = grant.get("expires_at")
        if expires_at is not None and expires_at <= current_time:
            continue

        code = grant.get("code")
        effect = grant.get("effect")
        validate_permission_codes([code])
        if effect not in {"ALLOW", "DENY"}:
            raise ValueError(f"Invalid grant effect for {code}: {effect!r}")
        if code in NEVER_GRANTABLE or code in _PLATFORM_ONLY_PERMISSIONS:
            raise ValueError(f"Permission can never be granted: {code}")
        if code in MANDATORY_PERMISSIONS and effect == "DENY":
            raise ValueError(f"Mandatory permission cannot be denied: {code}")
        if code != "reports.export" and code not in ROLE_PERMISSION_ENVELOPES[role]:
            raise ValueError(f"Permission is outside the {role} role envelope: {code}")
        if code == "reports.export" and role != "ADMIN":
            raise ValueError("Report export is restricted to explicit ADMIN grants.")
        validated_grants.append((code, effect))

    # Individual grants take precedence over role customizations in either direction.
    for code, effect in validated_grants:
        if effect == "ALLOW":
            effective.add(code)
        else:
            effective.discard(code)

    # Mandatory permissions and hard restrictions are absolute guardrails.
    effective.update(MANDATORY_PERMISSIONS)
    effective.difference_update(NEVER_GRANTABLE)
    effective.difference_update(_PLATFORM_ONLY_PERMISSIONS)
    effective.discard("reports.export")
    if role == "ADMIN" and any(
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
