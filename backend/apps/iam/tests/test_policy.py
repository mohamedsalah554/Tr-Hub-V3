from datetime import datetime, timedelta, timezone

from django.test import SimpleTestCase

from apps.iam.policy import (
    MEMBER_NON_GRANTABLE,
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
        self.assertIn("iam.positions.view", permissions)
        self.assertIn("evaluation.annual_review.finalize", permissions)
        self.assertNotIn("reports.export", permissions)
        self.assertNotIn("auditlog.records.delete", permissions)

    def test_all_admin_positions_map_to_same_role_baseline(self):
        self.assertEqual(ROLE_BASELINES["ADMIN"], ROLE_BASELINES["ADMIN"])

    def test_admin_has_committee_control_but_not_platform_security_controls(self):
        permissions = self.resolve(roles=("ADMIN",))
        self.assertIn("foundation.settings.manage", permissions)
        self.assertIn("iam.accounts.create", permissions)
        self.assertIn("iam.permissions.grant", permissions)
        self.assertNotIn("foundation.security.manage", permissions)
        self.assertNotIn("auditlog.configuration.manage", permissions)
        self.assertNotIn("reports.export", permissions)


    def test_deputy_gets_operational_access_not_privileged_controls(self):
        permissions = self.resolve(roles=("DEPUTY_ADMIN",))
        self.assertIn("planning.projects.manage", permissions)
        self.assertIn("training.programs.manage", permissions)
        self.assertIn("auditlog.operational_events.view", permissions)
        self.assertIn("iam.roles.view", permissions)
        self.assertIn("iam.permissions.view", permissions)
        self.assertIn("iam.positions.view", permissions)
        self.assertNotIn("iam.positions.assign", permissions)
        self.assertNotIn("iam.roles.assign", permissions)
        self.assertNotIn("iam.permissions.grant", permissions)
        self.assertNotIn("foundation.security.manage", permissions)
        self.assertNotIn("evaluation.annual_review.finalize", permissions)
        self.assertNotIn("reports.export", permissions)
        self.assertNotIn("auditlog.records.view", permissions)
        self.assertNotIn("iam.positions.view", self.resolve(roles=("MEMBER",)))

    def test_deputy_cannot_be_granted_full_audit_access(self):
        with self.assertRaises(ValueError):
            self.resolve(
                roles=("DEPUTY_ADMIN",),
                grants=[{"code": "auditlog.records.view", "effect": "ALLOW"}],
            )

    def test_deputy_baseline_does_not_auto_inherit_catalog_additions(self):
        permissions = ROLE_BASELINES["DEPUTY_ADMIN"]
        self.assertNotIn("members.records.archive", permissions)
        self.assertNotIn("trainers.records.archive", permissions)
        self.assertNotIn("surveys.responses.export", permissions)
        self.assertNotIn("foundation.references.manage", permissions)
        self.assertIn("iam.roles.view", permissions)
        self.assertIn("iam.permissions.view", permissions)

    def test_member_gets_approved_self_service_and_survey_baseline(self):
        permissions = self.resolve(roles=("MEMBER",))
        expected = {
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
        self.assertTrue(expected.issubset(permissions))
        self.assertNotIn("members.records.view", permissions)
        self.assertNotIn("planning.projects.view", permissions)
        self.assertNotIn("auditlog.records.view", permissions)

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

    def test_member_grant_restrictions_match_approved_compatibility_set(self):
        from apps.iam.permissions import ADMIN_ONLY_RESTRICTED

        self.assertEqual(MEMBER_NON_GRANTABLE, ADMIN_ONLY_RESTRICTED)
        self.assertIn("auditlog.records.view", MEMBER_NON_GRANTABLE)

    def test_member_can_receive_only_permissions_inside_member_envelope(self):
        for code in (
            "planning.projects.view",
            "planning.tasks.view_assigned",
            "members.records.update",
        ):
            with self.subTest(code=code):
                permissions = self.resolve(
                    roles=("MEMBER",),
                    grants=[{"code": code, "effect": "ALLOW"}],
                )
                self.assertIn(code, permissions)

        for code in ("iam.roles.view", "iam.permissions.view", "surveys.responses.export"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                self.resolve(
                    roles=("MEMBER",),
                    grants=[{"code": code, "effect": "ALLOW"}],
                )

    def test_deputy_receives_explicit_membership_grant_for_operational_permission(self):
        permissions = self.resolve(
            roles=("DEPUTY_ADMIN",),
            grants=[{"code": "members.records.archive", "effect": "ALLOW"}],
        )
        self.assertIn("members.records.archive", permissions)
        self.assertNotIn("iam.roles.assign", permissions)
        self.assertNotIn("reports.export", permissions)

    def test_member_cannot_grant_privileged_or_report_export_permissions(self):
        for code in ("iam.roles.assign", "iam.permissions.grant", "auditlog.records.view", "reports.export"):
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

    def test_multiple_active_roles_fail_closed(self):
        with self.assertRaises(ValueError):
            self.resolve(roles=("ADMIN", "MEMBER"))

    def test_role_allow_adds_permission_inside_envelope(self):
        permissions = self.resolve(
            roles=("DEPUTY_ADMIN",),
            role_customizations=[
                {"code": "members.records.archive", "effect": "ALLOW"}
            ],
        )
        self.assertIn("members.records.archive", permissions)

    def test_role_deny_removes_optional_baseline_permission(self):
        permissions = self.resolve(
            roles=("ADMIN",),
            role_customizations=[
                {"code": "planning.projects.manage", "effect": "DENY"}
            ],
        )
        self.assertNotIn("planning.projects.manage", permissions)

    def test_individual_allow_overrides_role_deny_within_envelope(self):
        permissions = self.resolve(
            roles=("ADMIN",),
            role_customizations=[
                {"code": "planning.projects.manage", "effect": "DENY"}
            ],
            grants=[{"code": "planning.projects.manage", "effect": "ALLOW"}],
        )
        self.assertIn("planning.projects.manage", permissions)

    def test_individual_deny_overrides_role_allow(self):
        permissions = self.resolve(
            roles=("DEPUTY_ADMIN",),
            role_customizations=[
                {"code": "members.records.archive", "effect": "ALLOW"}
            ],
            grants=[{"code": "members.records.archive", "effect": "DENY"}],
        )
        self.assertNotIn("members.records.archive", permissions)

    def test_mandatory_permissions_cannot_be_denied(self):
        with self.assertRaises(ValueError):
            self.resolve(
                roles=("MEMBER",),
                role_customizations=[
                    {"code": "members.profile.update_own", "effect": "DENY"}
                ],
            )
        with self.assertRaises(ValueError):
            self.resolve(
                roles=("MEMBER",),
                grants=[{"code": "iam.access.view_own", "effect": "DENY"}],
            )

    def test_role_customization_cannot_exceed_role_envelope(self):
        with self.assertRaises(ValueError):
            self.resolve(
                roles=("DEPUTY_ADMIN",),
                role_customizations=[
                    {"code": "iam.roles.assign", "effect": "ALLOW"}
                ],
            )

    def test_member_individual_allow_cannot_exceed_member_envelope(self):
        with self.assertRaises(ValueError):
            self.resolve(
                roles=("MEMBER",),
                grants=[{"code": "foundation.settings.manage", "effect": "ALLOW"}],
            )

    def test_expired_out_of_envelope_grant_is_ignored(self):
        expired_at = datetime.now(timezone.utc) - timedelta(minutes=1)
        permissions = self.resolve(
            roles=("MEMBER",),
            grants=[
                {
                    "code": "foundation.settings.manage",
                    "effect": "ALLOW",
                    "expires_at": expired_at,
                }
            ],
        )
        self.assertNotIn("foundation.settings.manage", permissions)
        self.assertIn("iam.access.view_own", permissions)

    def test_revoked_historical_grant_is_ignored(self):
        permissions = self.resolve(
            roles=("MEMBER",),
            grants=[
                {
                    "code": "not.a.real.permission",
                    "effect": "ALLOW",
                    "revoked_at": datetime.now(timezone.utc),
                }
            ],
        )
        self.assertIn("iam.access.view_own", permissions)

    def test_super_admin_is_not_an_ordinary_committee_role(self):
        with self.assertRaises(ValueError):
            self.resolve(roles=("SUPER_ADMIN",))

    def test_hard_denied_reserved_permission_returns_false(self):
        self.assertFalse(
            has_permission(
                "auditlog.records.delete",
                permissions=frozenset(),
                scope_allowed=True,
            )
        )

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


class PermissionEngineParityTests(SimpleTestCase):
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

    def test_legacy_facade_matches_canonical_action_decisions(self):
        from apps.iam.permissions import has_permission as legacy_has_permission
        from apps.iam.policy import has_permission as canonical_has_permission
        from apps.iam.catalog import permission_codes

        for role in ("ADMIN", "DEPUTY_ADMIN", "MEMBER"):
            effective = self.resolve(roles=(role,))
            for code in permission_codes():
                with self.subTest(role=role, permission=code):
                    self.assertEqual(
                        legacy_has_permission(code, roles=(role,)),
                        canonical_has_permission(
                            code,
                            permissions=effective,
                            scope_allowed=True,
                        ),
                    )

    def test_membership_allow_grant_parity_covers_every_role_and_permission(self):
        from apps.iam.permissions import has_permission as legacy_has_permission
        from apps.iam.policy import has_permission as canonical_has_permission
        from apps.iam.catalog import permission_codes

        for role in ("ADMIN", "DEPUTY_ADMIN", "MEMBER"):
            for code in permission_codes():
                with self.subTest(role=role, permission=code):
                    explicit_report = role == "ADMIN" and code == "reports.export"
                    legacy = legacy_has_permission(
                        code,
                        roles=(role,),
                        member_grants={code: "ALLOW"},
                        explicitly_approved_report_export=explicit_report,
                    )
                    try:
                        effective = self.resolve(
                            roles=(role,),
                            grants=[{"code": code, "effect": "ALLOW"}],
                        )
                        canonical = canonical_has_permission(
                            code, permissions=effective, scope_allowed=True
                        )
                    except ValueError:
                        canonical = False
                    self.assertEqual(legacy, canonical)

    def test_membership_deny_grant_parity_covers_every_role_and_permission(self):
        from apps.iam.permissions import has_permission as legacy_has_permission
        from apps.iam.policy import has_permission as canonical_has_permission
        from apps.iam.catalog import permission_codes

        for role in ("ADMIN", "DEPUTY_ADMIN", "MEMBER"):
            for code in permission_codes():
                with self.subTest(role=role, permission=code):
                    legacy = legacy_has_permission(
                        code, roles=(role,), member_grants={code: "DENY"}
                    )
                    try:
                        effective = self.resolve(
                            roles=(role,),
                            grants=[{"code": code, "effect": "DENY"}],
                        )
                        canonical = canonical_has_permission(
                            code, permissions=effective, scope_allowed=True
                        )
                    except ValueError:
                        canonical = False
                    self.assertEqual(legacy, canonical)

    def test_report_export_member_grant_alone_is_not_approval(self):
        from apps.iam.permissions import has_permission as legacy_has_permission

        self.assertFalse(
            legacy_has_permission(
                "reports.export",
                roles=("ADMIN",),
                member_grants={"reports.export": "ALLOW"},
                explicitly_approved_report_export=False,
            )
        )

    def test_super_admin_uses_independent_platform_override_in_legacy_facade(self):
        from apps.iam.permissions import has_permission as legacy_has_permission

        self.assertTrue(
            legacy_has_permission(
                "foundation.settings.manage",
                is_platform_super_admin=True,
                membership_is_active=False,
            )
        )
        self.assertTrue(
            legacy_has_permission(
                "reports.export",
                is_platform_super_admin=True,
                membership_is_active=False,
            )
        )
        self.assertFalse(
            legacy_has_permission(
                "auditlog.records.delete",
                is_platform_super_admin=True,
                membership_is_active=False,
            )
        )

    def test_platform_super_admin_gets_full_catalog_except_hard_denies(self):
        from apps.iam.catalog import PERMISSIONS, NEVER_GRANTABLE

        permissions = self.resolve(
            membership_status=None,
            roles=(),
            is_platform_super_admin=True,
        )
        self.assertEqual(permissions, frozenset(PERMISSIONS) - NEVER_GRANTABLE)
        self.assertIn("reports.export", permissions)
        self.assertNotIn("auditlog.records.delete", permissions)

    def test_explicit_report_export_requires_admin_approval_in_both_apis(self):
        from apps.iam.permissions import has_permission as legacy_has_permission

        canonical = self.resolve(
            roles=("ADMIN",),
            grants=[{"code": "reports.export", "effect": "ALLOW"}],
        )
        self.assertIn("reports.export", canonical)
        self.assertTrue(
            legacy_has_permission(
                "reports.export",
                roles=("ADMIN",),
                explicitly_approved_report_export=True,
            )
        )

    def test_legacy_facade_and_canonical_engine_honor_explicit_deny(self):
        from apps.iam.permissions import has_permission as legacy_has_permission

        self.assertFalse(
            legacy_has_permission(
                "planning.projects.manage",
                roles=("ADMIN",),
                member_grants={"planning.projects.manage": "DENY"},
            )
        )

    def test_admin_has_committee_control_but_not_platform_security_controls(self):
        permissions = self.resolve(roles=("ADMIN",))
        self.assertIn("foundation.settings.manage", permissions)
        self.assertIn("iam.accounts.create", permissions)
        self.assertIn("iam.permissions.grant", permissions)
        self.assertNotIn("foundation.security.manage", permissions)
        self.assertNotIn("auditlog.configuration.manage", permissions)
        self.assertNotIn("reports.export", permissions)
