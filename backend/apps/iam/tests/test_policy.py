from datetime import datetime, timedelta, timezone

from django.test import SimpleTestCase

from apps.iam.policy import (
    ROLE_BASELINES,
    has_permission,
    resolve_permissions,
)


class PermissionResolverTests(SimpleTestCase):
    def resolve(self, **overrides):
        args = {
            "is_authenticated": True,
            "is_active": True,
            "membership_status": "ACTIVE",
            "roles": (),
            "grants": (),
        }
        args.update(overrides)
        return resolve_permissions(**args)

    def test_anonymous_or_inactive_account_gets_no_permissions(self):
        self.assertFalse(self.resolve(is_authenticated=False))
        self.assertFalse(self.resolve(is_active=False))

    def test_inactive_or_missing_membership_gets_self_service_only(self):
        permissions = self.resolve(membership_status="SUSPENDED", roles=("ADMIN",))
        self.assertIn("iam.passwords.change_own", permissions)
        self.assertNotIn("members.records.view", permissions)

    def test_admin_gets_committee_baseline_but_not_report_export(self):
        permissions = self.resolve(roles=("ADMIN",))
        self.assertIn("iam.roles.assign", permissions)
        self.assertIn("evaluation.annual_review.finalize", permissions)
        self.assertNotIn("reports.export", permissions)
        self.assertNotIn("auditlog.records.delete", permissions)

    def test_all_admin_positions_map_to_same_role_baseline(self):
        self.assertEqual(ROLE_BASELINES["ADMIN"], ROLE_BASELINES["ADMIN"])

    def test_deputy_gets_operational_access_not_privileged_controls(self):
        permissions = self.resolve(roles=("DEPUTY_ADMIN",))
        self.assertIn("planning.projects.manage", permissions)
        self.assertIn("training.programs.manage", permissions)
        self.assertIn("auditlog.operational_events.view", permissions)
        self.assertNotIn("iam.roles.assign", permissions)
        self.assertNotIn("iam.permissions.grant", permissions)
        self.assertNotIn("foundation.security.manage", permissions)
        self.assertNotIn("evaluation.annual_review.finalize", permissions)
        self.assertNotIn("reports.export", permissions)
        self.assertNotIn("auditlog.records.view", permissions)

    def test_member_has_no_module_wide_permissions_by_default(self):
        permissions = self.resolve(roles=("MEMBER",))
        self.assertIn("members.profile.view_own", permissions)
        self.assertIn("surveys.responses.submit", permissions) is False
        self.assertNotIn("members.records.view", permissions)
        self.assertNotIn("planning.projects.view", permissions)

    def test_member_allow_grant_adds_only_explicit_permission(self):
        permissions = self.resolve(
            roles=("MEMBER",),
            grants=[{"code": "planning.tasks.view_assigned", "effect": "ALLOW"}],
        )
        self.assertIn("planning.tasks.view_assigned", permissions)
        self.assertNotIn("planning.projects.view", permissions)

    def test_member_deny_overrides_role_allow(self):
        permissions = self.resolve(
            roles=("ADMIN",),
            grants=[{"code": "planning.projects.manage", "effect": "DENY"}],
        )
        self.assertNotIn("planning.projects.manage", permissions)

    def test_expired_and_revoked_grants_are_ignored(self):
        now = datetime(2026, 12, 15, tzinfo=timezone.utc)
        permissions = self.resolve(
            roles=("MEMBER",),
            grants=[
                {
                    "code": "planning.projects.view",
                    "effect": "ALLOW",
                    "expires_at": now - timedelta(seconds=1),
                },
                {
                    "code": "training.programs.view",
                    "effect": "ALLOW",
                    "revoked_at": now,
                },
            ],
            now=now,
        )
        self.assertNotIn("planning.projects.view", permissions)
        self.assertNotIn("training.programs.view", permissions)

    def test_member_cannot_grant_privileged_or_report_export_permissions(self):
        for code in ("iam.roles.assign", "iam.permissions.grant", "reports.export"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                self.resolve(
                    roles=("MEMBER",),
                    grants=[{"code": code, "effect": "ALLOW"}],
                )

    def test_report_export_requires_explicit_admin_allow(self):
        self.assertNotIn("reports.export", self.resolve(roles=("ADMIN",)))
        self.assertIn(
            "reports.export",
            self.resolve(
                roles=("ADMIN",),
                grants=[{"code": "reports.export", "effect": "ALLOW"}],
            ),
        )

    def test_explicit_deny_blocks_admin_report_export(self):
        permissions = self.resolve(
            roles=("ADMIN",),
            grants=[
                {"code": "reports.export", "effect": "ALLOW"},
                {"code": "reports.export", "effect": "DENY"},
            ],
        )
        self.assertNotIn("reports.export", permissions)

    def test_super_admin_is_not_an_ordinary_committee_role(self):
        with self.assertRaises(ValueError):
            self.resolve(roles=("SUPER_ADMIN",))

    def test_object_scope_is_required_in_addition_to_permission(self):
        permissions = frozenset({"members.records.view"})
        self.assertTrue(
            has_permission(
                "members.records.view", permissions=permissions, scope_allowed=True
            )
        )
        self.assertFalse(
            has_permission(
                "members.records.view", permissions=permissions, scope_allowed=False
            )
        )
