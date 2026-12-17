from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.auditlog.models import AuditEvent
from apps.iam.authorization import get_user_iam_context
from apps.iam.models import (
    CommitteeMembership,
    MembershipPermissionGrant,
    MembershipRole,
    OrganizationalPosition,
    Permission,
    Role,
    RolePermission,
)


class HybridPermissionManagementAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = self._user("committee.admin")
        self.deputy = self._user("committee.deputy")
        self.member = self._user("committee.member")
        self.other_admin = self._user("committee.admin2")
        self.super_admin = User.objects.create_user(
            username="platform.root",
            password="Strong-platform-password-2026!",
            is_platform_super_admin=True,
        )
        self.admin_membership = self._membership(self.admin, "CHAIR", "ADMIN")
        self.deputy_membership = self._membership(self.deputy, "DEPUTY_CHAIR", "DEPUTY_ADMIN")
        self.member_membership = self._membership(self.member, "MEMBER", "MEMBER")
        self.other_admin_membership = self._membership(self.other_admin, "GOV_COORDINATOR", "ADMIN")

    def _user(self, username):
        return User.objects.create_user(
            username=username,
            password="Strong-test-password-2026!",
        )

    def _membership(self, user, position_code, role_code):
        position, _ = OrganizationalPosition.objects.get_or_create(
            code=position_code,
            defaults={
                "name_ar": position_code,
                "name_en": position_code,
                "sort_order": 1,
            },
        )
        role, _ = Role.objects.get_or_create(
            code=role_code,
            defaults={"name_ar": role_code, "name_en": role_code},
        )
        membership = CommitteeMembership.objects.create(
            user=user,
            position=position,
            status=CommitteeMembership.Status.ACTIVE,
        )
        MembershipRole.objects.create(membership=membership, role=role)
        return membership

    def _as(self, user):
        self.client.force_authenticate(user=user)

    def _permission(self, code):
        return Permission.objects.get(code=code)

    def test_committee_admin_can_customize_deputy_and_member_roles(self):
        self._as(self.admin)
        response = self.client.put(
            "/api/iam/roles/MEMBER/permissions/planning.projects.view/",
            {"effect": "ALLOW", "reason": "Approved for the member role."},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        customization = RolePermission.objects.get(
            role__code="MEMBER",
            permission__code="planning.projects.view",
        )
        self.assertEqual(customization.effect, "ALLOW")
        self.assertEqual(customization.created_by, self.admin)
        self.assertEqual(customization.updated_by, self.admin)
        self.assertTrue(AuditEvent.objects.filter(
            event_code="iam.role_permission.changed",
            actor=self.admin,
            target_id=str(customization.pk),
        ).exists())

    def test_committee_admin_cannot_customize_admin_role(self):
        self._as(self.admin)
        response = self.client.put(
            "/api/iam/roles/ADMIN/permissions/planning.projects.manage/",
            {"effect": "DENY", "reason": "Test denied."},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
        self.assertFalse(RolePermission.objects.filter(role__code="ADMIN").exists())

    def test_platform_super_admin_can_customize_admin_role(self):
        self._as(self.super_admin)
        response = self.client.put(
            "/api/iam/roles/ADMIN/permissions/planning.projects.manage/",
            {"effect": "DENY", "reason": "Platform policy adjustment."},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            RolePermission.objects.get(
                role__code="ADMIN",
                permission__code="planning.projects.manage",
            ).effect,
            "DENY",
        )

    def test_role_deny_is_removed_by_delete_and_audited(self):
        role = Role.objects.get(code="MEMBER")
        customization = RolePermission.objects.create(
            role=role,
            permission=self._permission("planning.projects.view"),
            effect="ALLOW",
            reason="Temporary role-wide access.",
            created_by=self.admin,
            updated_by=self.admin,
        )
        self._as(self.admin)
        response = self.client.delete(
            "/api/iam/roles/MEMBER/permissions/planning.projects.view/"
        )
        self.assertEqual(response.status_code, 204)
        self.assertFalse(RolePermission.objects.filter(pk=customization.pk).exists())
        self.assertTrue(AuditEvent.objects.filter(
            event_code="iam.role_permission.removed",
            target_id=str(customization.pk),
        ).exists())

    def test_role_customization_requires_reason_and_envelope(self):
        self._as(self.admin)
        missing_reason = self.client.put(
            "/api/iam/roles/MEMBER/permissions/planning.projects.view/",
            {"effect": "ALLOW"},
            format="json",
        )
        self.assertEqual(missing_reason.status_code, 400)
        outside_envelope = self.client.put(
            "/api/iam/roles/MEMBER/permissions/foundation.settings.manage/",
            {"effect": "ALLOW", "reason": "Must be rejected."},
            format="json",
        )
        self.assertEqual(outside_envelope.status_code, 400)

    def test_committee_admin_can_grant_and_replace_non_admin_member_grant(self):
        self._as(self.admin)
        url = f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/"
        first = self.client.post(
            url,
            {
                "permission_code": "planning.projects.view",
                "effect": "ALLOW",
                "reason": "Initial assignment.",
            },
            format="json",
        )
        self.assertEqual(first.status_code, 201)
        second = self.client.post(
            url,
            {
                "permission_code": "planning.projects.view",
                "effect": "DENY",
                "reason": "Access withdrawn.",
            },
            format="json",
        )
        self.assertEqual(second.status_code, 201)
        self.assertEqual(
            MembershipPermissionGrant.objects.filter(
                membership=self.member_membership,
                permission__code="planning.projects.view",
                revoked_at__isnull=True,
            ).count(),
            1,
        )
        old = MembershipPermissionGrant.objects.get(pk=first.json()["id"])
        self.assertIsNotNone(old.revoked_at)
        self.assertEqual(second.json()["effect"], "DENY")

    def test_committee_admin_cannot_grant_self_or_an_admin_membership(self):
        self._as(self.admin)
        own = self.client.post(
            f"/api/iam/memberships/{self.admin_membership.pk}/permission-grants/",
            {
                "permission_code": "planning.projects.view",
                "effect": "ALLOW",
                "reason": "Self grant attempt.",
            },
            format="json",
        )
        self.assertEqual(own.status_code, 403)
        other_admin = self.client.post(
            f"/api/iam/memberships/{self.other_admin_membership.pk}/permission-grants/",
            {
                "permission_code": "planning.projects.view",
                "effect": "ALLOW",
                "reason": "Admin grant attempt.",
            },
            format="json",
        )
        self.assertEqual(other_admin.status_code, 403)

    def test_only_platform_super_admin_can_manage_admin_membership_grants(self):
        self._as(self.super_admin)
        response = self.client.post(
            f"/api/iam/memberships/{self.other_admin_membership.pk}/permission-grants/",
            {
                "permission_code": "planning.projects.view",
                "effect": "ALLOW",
                "reason": "Platform-approved exception.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)

    def test_deputy_and_member_cannot_manage_individual_grants(self):
        url = f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/"
        payload = {
            "permission_code": "planning.projects.view",
            "effect": "ALLOW",
            "reason": "Unauthorized attempt.",
        }
        self._as(self.deputy)
        self.assertEqual(self.client.post(url, payload, format="json").status_code, 403)
        self._as(self.member)
        self.assertEqual(self.client.post(url, payload, format="json").status_code, 403)


    def test_deputy_can_read_grants_but_cannot_manage_them(self):
        MembershipPermissionGrant.objects.create(
            membership=self.member_membership,
            permission=self._permission("planning.projects.view"),
            effect="ALLOW",
            reason="Read-only grant visibility test.",
            granted_by=self.admin,
        )
        url = f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/"
        self._as(self.deputy)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["membership_id"], self.member_membership.pk)
        self.assertNotIn("username", response.json())
        self.assertNotIn("username", response.json()["grants"][0])
        payload = {
            "permission_code": "planning.projects.view",
            "effect": "ALLOW",
            "reason": "Deputy must not create grants.",
        }
        self.assertEqual(self.client.post(url, payload, format="json").status_code, 403)
        grant_id = response.json()["grants"][0]["id"]
        self.assertEqual(self.client.delete(f"{url}{grant_id}/").status_code, 403)

    def test_member_cannot_read_other_members_grants(self):
        self._as(self.member)
        response = self.client.get(
            f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/"
        )
        self.assertEqual(response.status_code, 403)

    def test_member_grant_outside_envelope_and_mandatory_deny_are_rejected(self):
        self._as(self.admin)
        url = f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/"
        outside = self.client.post(
            url,
            {
                "permission_code": "foundation.settings.manage",
                "effect": "ALLOW",
                "reason": "Outside member envelope.",
            },
            format="json",
        )
        self.assertEqual(outside.status_code, 400)
        mandatory = self.client.post(
            url,
            {
                "permission_code": "iam.access.view_own",
                "effect": "DENY",
                "reason": "Cannot deny mandatory access.",
            },
            format="json",
        )
        self.assertEqual(mandatory.status_code, 400)

    def test_individual_allow_overrides_role_deny_and_is_audited(self):
        RolePermission.objects.create(
            role=Role.objects.get(code="MEMBER"),
            permission=self._permission("surveys.forms.view"),
            effect="DENY",
            reason="Role-level restriction.",
            created_by=self.admin,
            updated_by=self.admin,
        )
        self._as(self.admin)
        response = self.client.post(
            f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/",
            {
                "permission_code": "surveys.forms.view",
                "effect": "ALLOW",
                "reason": "Approved individual exception.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        _, effective = get_user_iam_context(self.member)
        self.assertIn("surveys.forms.view", effective)

    def test_temporary_grant_requires_timezone_and_future_expiry(self):
        self._as(self.admin)
        url = f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/"
        response = self.client.post(
            url,
            {
                "permission_code": "planning.projects.view",
                "effect": "ALLOW",
                "reason": "Temporary access.",
                "expires_at": "2026-01-01T00:00:00",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_grant_revoke_is_audited(self):
        self._as(self.admin)
        created = self.client.post(
            f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/",
            {
                "permission_code": "planning.projects.view",
                "effect": "ALLOW",
                "reason": "Access for a specific task.",
            },
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        revoked = self.client.delete(
            f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/{created.json()['id']}/"
        )
        self.assertEqual(revoked.status_code, 204)
        self.assertTrue(AuditEvent.objects.filter(
            event_code="iam.permission_grant.revoked",
            target_id=str(created.json()["id"]),
        ).exists())
    def test_new_grants_require_active_membership_and_active_account(self):
        url = f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/"
        payload = {
            "permission_code": "planning.projects.view",
            "effect": "ALLOW",
            "reason": "Must require an active membership.",
        }

        self.member_membership.status = CommitteeMembership.Status.INACTIVE
        self.member_membership.ended_at = timezone.now()
        self.member_membership.end_reason = "RESIGNATION"
        self.member_membership.save(
            update_fields=["status", "ended_at", "end_reason", "updated_at"]
        )

        self._as(self.admin)
        admin_response = self.client.post(url, payload, format="json")
        self.assertEqual(admin_response.status_code, 409)

        self._as(self.super_admin)
        platform_response = self.client.post(url, payload, format="json")
        self.assertEqual(platform_response.status_code, 409)
        self.assertFalse(MembershipPermissionGrant.objects.filter(
            membership=self.member_membership,
            permission__code="planning.projects.view",
            revoked_at__isnull=True,
        ).exists())

        self.member_membership.status = CommitteeMembership.Status.ACTIVE
        self.member_membership.ended_at = None
        self.member_membership.end_reason = None
        self.member_membership.save(
            update_fields=["status", "ended_at", "end_reason", "updated_at"]
        )
        self.member.is_active = False
        self.member.save(update_fields=["is_active"])

        inactive_account_response = self.client.post(url, payload, format="json")
        self.assertEqual(inactive_account_response.status_code, 409)



    def test_role_customization_read_access_for_admin_deputy_and_platform_super_admin(self):
        role = Role.objects.get(code="MEMBER")
        RolePermission.objects.create(
            role=role,
            permission=self._permission("planning.projects.view"),
            effect="ALLOW",
            reason="Visible customization for read access test.",
            created_by=self.admin,
            updated_by=self.admin,
        )
        url = "/api/iam/roles/MEMBER/permissions/"

        for principal in (self.admin, self.deputy, self.super_admin):
            with self.subTest(principal=principal.username):
                self._as(principal)
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["role"], "MEMBER")
                self.assertIn("planning.projects.view", response.json()["baseline"])
                self.assertIn("planning.projects.view", response.json()["envelope"])
                self.assertEqual(
                    response.json()["customizations"][0]["permission_code"],
                    "planning.projects.view",
                )

    def test_member_cannot_read_role_customizations(self):
        self._as(self.member)
        response = self.client.get("/api/iam/roles/MEMBER/permissions/")
        self.assertEqual(response.status_code, 403)

    def test_inactive_membership_can_read_historical_permission_grants(self):
        url = f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/"
        active = MembershipPermissionGrant.objects.create(
            membership=self.member_membership,
            permission=self._permission("planning.projects.view"),
            effect="ALLOW",
            reason="Grant retained for historical visibility.",
            granted_by=self.admin,
        )
        previous = MembershipPermissionGrant.objects.create(
            membership=self.member_membership,
            permission=self._permission("planning.tasks.view_assigned"),
            effect="DENY",
            reason="Earlier grant retained in history.",
            granted_by=self.admin,
            revoked_by=self.admin,
            revoked_at=timezone.now(),
        )
        self.member_membership.status = CommitteeMembership.Status.INACTIVE
        self.member_membership.ended_at = timezone.now()
        self.member_membership.end_reason = "RESIGNATION"
        self.member_membership.save(
            update_fields=["status", "ended_at", "end_reason", "updated_at"]
        )

        self._as(self.admin)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        grant_ids = {row["id"] for row in response.json()["grants"]}
        self.assertEqual(grant_ids, {active.pk, previous.pk})
        previous_row = next(row for row in response.json()["grants"] if row["id"] == previous.pk)
        self.assertIsNotNone(previous_row["revoked_at"])

    def test_admin_can_revoke_existing_grant_for_inactive_membership(self):
        grant = MembershipPermissionGrant.objects.create(
            membership=self.member_membership,
            permission=self._permission("planning.projects.view"),
            effect="ALLOW",
            reason="Grant must remain revocable after membership end.",
            granted_by=self.admin,
        )
        self.member_membership.status = CommitteeMembership.Status.INACTIVE
        self.member_membership.ended_at = timezone.now()
        self.member_membership.end_reason = "RESIGNATION"
        self.member_membership.save(
            update_fields=["status", "ended_at", "end_reason", "updated_at"]
        )

        self._as(self.admin)
        response = self.client.delete(
            f"/api/iam/memberships/{self.member_membership.pk}/permission-grants/{grant.pk}/"
        )
        self.assertEqual(response.status_code, 204)
        grant.refresh_from_db()
        self.assertIsNotNone(grant.revoked_at)
        self.assertEqual(grant.revoked_by, self.admin)
        self.assertTrue(AuditEvent.objects.filter(
            event_code="iam.permission_grant.revoked",
            target_id=str(grant.pk),
            actor=self.admin,
        ).exists())
