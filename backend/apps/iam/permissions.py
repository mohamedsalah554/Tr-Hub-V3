"""Static IAM permission policy primitives.

This module deliberately has no database dependency. Persisted role/grant models and
endpoint wiring are a later step after the database implementation gate is cleared.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping

ADMIN = "ADMIN"
DEPUTY_ADMIN = "DEPUTY_ADMIN"
MEMBER = "MEMBER"

# Immutable codes approved in docs/IAM-PERMISSION-CATALOG-v1.0.md.
PERMISSION_CODES = frozenset(
    """
    foundation.settings.view
    foundation.settings.manage
    foundation.references.view
    foundation.references.manage
    foundation.security.manage
    iam.accounts.view
    iam.accounts.create
    iam.accounts.update
    iam.accounts.activate
    iam.accounts.deactivate
    iam.memberships.view
    iam.memberships.manage
    iam.positions.assign
    iam.roles.view
    iam.roles.assign
    iam.permissions.view
    iam.permissions.grant
    iam.sessions.revoke_all
    iam.passwords.reset
    iam.access.view_own
    iam.passwords.change_own
    members.records.view
    members.records.create
    members.records.update
    members.records.archive
    members.profile.view_own
    members.profile.update_own
    planning.annual_plans.view
    planning.annual_plans.manage
    planning.period_plans.view
    planning.period_plans.manage
    planning.projects.view
    planning.projects.manage
    planning.tasks.view_assigned
    planning.tasks.manage_assigned
    training.programs.view
    training.programs.manage
    training.registrations.view
    training.registrations.manage
    training.attendance.view
    training.attendance.manage
    training.certificates.view
    training.certificates.manage
    surveys.forms.view
    surveys.forms.manage
    surveys.responses.submit
    surveys.responses.view_own
    surveys.responses.view
    surveys.responses.export
    trainers.records.view
    trainers.records.create
    trainers.records.update
    trainers.records.archive
    trainers.assignments.manage
    trainers.evaluations.view
    trainers.evaluations.manage
    evaluation.forms.view
    evaluation.forms.manage
    evaluation.assignments.view
    evaluation.assignments.manage
    evaluation.responses.submit_assigned
    evaluation.responses.view_assigned
    evaluation.annual_review.view
    evaluation.annual_review.finalize
    evaluation.annual_review.reopen
    auditlog.records.view
    auditlog.operational_events.view
    auditlog.configuration.manage
    reports.export
    """.split()
)

# Platform safety restrictions cannot be overridden by a committee role or member grant.
HARD_DENIED_PERMISSIONS = frozenset({"auditlog.records.delete"})

# Privileged capabilities cannot be escalated through a member-specific ALLOW.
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
    "evaluation.annual_review.finalize",
    "evaluation.annual_review.reopen",
    "reports.export",
})

# Broad ADMIN baseline. General report export is intentionally excluded and
# requires a separate account-level approval path.
ADMIN_PERMISSIONS = PERMISSION_CODES - {"reports.export"}

# DEPUTY_ADMIN gets operational access across business modules, but not
# committee access-control administration, security configuration, export,
# audit configuration, or privileged annual-review finalization/reopening.
DEPUTY_ADMIN_PERMISSIONS = frozenset(
    """
    foundation.settings.view
    foundation.references.view
    iam.accounts.view
    iam.memberships.view
    iam.roles.view
    iam.permissions.view
    iam.access.view_own
    iam.passwords.change_own
    members.records.view
    members.records.create
    members.records.update
    members.profile.view_own
    members.profile.update_own
    planning.annual_plans.view
    planning.annual_plans.manage
    planning.period_plans.view
    planning.period_plans.manage
    planning.projects.view
    planning.projects.manage
    planning.tasks.view_assigned
    planning.tasks.manage_assigned
    training.programs.view
    training.programs.manage
    training.registrations.view
    training.registrations.manage
    training.attendance.view
    training.attendance.manage
    training.certificates.view
    training.certificates.manage
    surveys.forms.view
    surveys.forms.manage
    surveys.responses.submit
    surveys.responses.view_own
    surveys.responses.view
    trainers.records.view
    trainers.records.create
    trainers.records.update
    trainers.assignments.manage
    trainers.evaluations.view
    trainers.evaluations.manage
    evaluation.forms.view
    evaluation.forms.manage
    evaluation.assignments.view
    evaluation.assignments.manage
    evaluation.responses.submit_assigned
    evaluation.responses.view_assigned
    evaluation.annual_review.view
    auditlog.operational_events.view
    """.split()
)

# MEMBER receives only self-service/survey participation by default.
# All other access must be assigned at member + record scope.
MEMBER_BASE_PERMISSIONS = frozenset(
    {
        "iam.access.view_own",
        "iam.passwords.change_own",
        "members.profile.view_own",
        "members.profile.update_own",
        "surveys.forms.view",
        "surveys.responses.submit",
        "surveys.responses.view_own",
        "evaluation.assignments.view",
        "evaluation.responses.submit_assigned",
    }
)

ROLE_PERMISSIONS = {
    ADMIN: ADMIN_PERMISSIONS,
    DEPUTY_ADMIN: DEPUTY_ADMIN_PERMISSIONS,
    MEMBER: MEMBER_BASE_PERMISSIONS,
}


def is_known_permission(permission_code: str) -> bool:
    """Return whether a code belongs to the approved static catalog."""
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
    """Evaluate a committee permission with deny-overrides semantics.

    Resource ownership/assignment checks must still be performed by the caller.
    This helper intentionally does not grant committee access to platform
    Super Admin identities without a committee membership.
    """
    if not account_is_active or not membership_is_active:
        return False
    if is_platform_super_admin:
        return False
    if permission_code in HARD_DENIED_PERMISSIONS or not is_known_permission(permission_code):
        return False

    role_set = set(roles)
    grants = member_grants or {}
    effect = grants.get(permission_code)

    if effect == "DENY":
        return False

    if permission_code == "reports.export":
        return ADMIN in role_set and explicitly_approved_report_export and effect != "DENY"

    if permission_code in ADMIN_ONLY_RESTRICTED and MEMBER in role_set:
        return False

    if effect == "ALLOW":
        # Individual grants are exceptions for ordinary operational permissions.
        # Privileged account/security capabilities are never member-escalatable.
        if permission_code in ADMIN_ONLY_RESTRICTED:
            return False
        return True

    return any(permission_code in ROLE_PERMISSIONS.get(role, ()) for role in role_set)
