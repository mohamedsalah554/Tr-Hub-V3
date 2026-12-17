from django.test import SimpleTestCase

from apps.iam.permissions import (
    ADMIN,
    DEPUTY_ADMIN,
    MEMBER,
    PERMISSION_CODES,
    has_permission,
    is_known_permission,
)


class PermissionCatalogTests(SimpleTestCase):
    def test_every_catalog_code_is_unique_and_known(self):
        self.assertEqual(len(PERMISSION_CODES), len(set(PERMISSION_CODES)))
        self.assertTrue(is_known_permission("iam.roles.assign"))
        self.assertFalse(is_known_permission("iam.unknown.do_anything"))

    def test_admin_has_committee_administration_permissions(self):
        self.assertTrue(has_permission("iam.roles.assign", roles=[ADMIN]))
        self.assertFalse(has_permission("foundation.security.manage", roles=[ADMIN]))

    def test_deputy_admin_can_manage_operational_projects(self):
        self.assertTrue(has_permission("planning.projects.manage", roles=[DEPUTY_ADMIN]))

    def test_deputy_admin_cannot_assign_roles_or_permissions(self):
        self.assertFalse(has_permission("iam.roles.assign", roles=[DEPUTY_ADMIN]))
        self.assertFalse(has_permission("iam.permissions.grant", roles=[DEPUTY_ADMIN]))

    def test_deputy_admin_cannot_manage_security_or_export_reports(self):
        self.assertFalse(has_permission("foundation.security.manage", roles=[DEPUTY_ADMIN]))
        self.assertFalse(has_permission("reports.export", roles=[DEPUTY_ADMIN]))

    def test_report_export_requires_explicit_admin_approval(self):
        self.assertFalse(has_permission("reports.export", roles=[ADMIN]))
        self.assertTrue(
            has_permission(
                "reports.export",
                roles=[ADMIN],
                explicitly_approved_report_export=True,
            )
        )

    def test_member_has_only_self_service_and_survey_baseline(self):
        self.assertTrue(has_permission("iam.access.view_own", roles=[MEMBER]))
        self.assertTrue(has_permission("surveys.responses.submit", roles=[MEMBER]))
        self.assertFalse(has_permission("planning.projects.manage", roles=[MEMBER]))
        self.assertFalse(has_permission("members.records.view", roles=[MEMBER]))

    def test_member_specific_allow_grants_an_assigned_permission(self):
        self.assertTrue(
            has_permission(
                "planning.projects.view",
                roles=[MEMBER],
                member_grants={"planning.projects.view": "ALLOW"},
            )
        )

    def test_explicit_deny_overrides_role_allow(self):
        self.assertFalse(
            has_permission(
                "planning.projects.manage",
                roles=[ADMIN],
                member_grants={"planning.projects.manage": "DENY"},
            )
        )

    def test_explicit_allow_cannot_grant_privileged_access_control(self):
        self.assertFalse(
            has_permission(
                "iam.roles.assign",
                roles=[MEMBER],
                member_grants={"iam.roles.assign": "ALLOW"},
            )
        )
        self.assertFalse(
            has_permission(
                "iam.permissions.grant",
                roles=[MEMBER],
                member_grants={"iam.permissions.grant": "ALLOW"},
            )
        )

    def test_inactive_account_or_membership_is_always_denied(self):
        self.assertFalse(
            has_permission(
                "planning.projects.manage",
                roles=[ADMIN],
                account_is_active=False,
            )
        )
        self.assertFalse(
            has_permission(
                "planning.projects.manage",
                roles=[ADMIN],
                membership_is_active=False,
            )
        )

    def test_platform_super_admin_has_platform_override_without_committee_role(self):
        self.assertTrue(
            has_permission(
                "foundation.settings.manage",
                is_platform_super_admin=True,
                membership_is_active=False,
            )
        )
        self.assertTrue(
            has_permission(
                "reports.export",
                is_platform_super_admin=True,
                membership_is_active=False,
            )
        )
        self.assertFalse(
            has_permission(
                "auditlog.records.delete",
                is_platform_super_admin=True,
                membership_is_active=False,
            )
        )

    def test_audit_records_cannot_be_deleted(self):
        self.assertFalse(has_permission("auditlog.records.delete", roles=[ADMIN]))


    def test_member_allow_cannot_escalate_privileged_capabilities(self):
        restricted_codes = (
            "iam.accounts.create",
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
        )
        for code in restricted_codes:
            with self.subTest(code=code):
                self.assertFalse(
                    has_permission(
                        code,
                        roles=[MEMBER],
                        member_grants={code: "ALLOW"},
                    )
                )

    def test_multiple_roles_combine_without_member_role_cancelling_admin(self):
        self.assertTrue(
            has_permission(
                "iam.roles.assign",
                roles=[ADMIN, MEMBER],
            )
        )
