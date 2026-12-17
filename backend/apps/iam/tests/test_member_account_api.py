from unittest.mock import patch

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.auditlog.models import AuditEvent
from apps.iam.models import (CommitteeMembership, MembershipPermissionGrant, MembershipRole, OrganizationalPosition, Permission, Role)


class MemberAccountManagementAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user(
            username="committee.admin",
            password="Strong-admin-password-2026!",
        )
        self.admin_membership = self._membership(
            self.admin, "CHAIR", "ADMIN"
        )
        self.deputy = User.objects.create_user(
            username="committee.deputy",
            password="Strong-deputy-password-2026!",
        )
        self._membership(self.deputy, "DEPUTY_CHAIR", "DEPUTY_ADMIN")
        self.member = User.objects.create_user(
            username="committee.member",
            password="Strong-member-password-2026!",
        )
        self._membership(self.member, "MEMBER", "MEMBER")

    def _membership(self, user, position_code, role_code):
        position, _ = OrganizationalPosition.objects.get_or_create(
            code=position_code,
            defaults={
                "name_ar": position_code,
                "name_en": position_code.replace("_", " ").title(),
                "sort_order": 1,
                "is_active": True,
            },
        )
        role, _ = Role.objects.get_or_create(
            code=role_code,
            defaults={
                "name_ar": role_code,
                "name_en": role_code,
                "is_system": True,
                "is_active": True,
            },
        )
        membership = CommitteeMembership.objects.create(
            user=user,
            position=position,
            status=CommitteeMembership.Status.ACTIVE,
        )
        MembershipRole.objects.create(
            membership=membership,
            role=role,
            assigned_by=self.admin if hasattr(self, "admin") else None,
        )
        return membership

    def _as(self, user):
        self.client.force_authenticate(user=user)

    def test_anonymous_cannot_list_committee_accounts(self):
        response = self.client.get("/api/iam/accounts/")
        self.assertIn(response.status_code, (401, 403))

    def test_platform_super_admin_has_platform_control_without_committee_membership(self):
        super_admin = User.objects.create_user(
            username="platform.root",
            password="Strong-root-password-2026!",
            is_platform_super_admin=True,
        )
        self.assertFalse(CommitteeMembership.objects.filter(user=super_admin).exists())
        self._as(super_admin)

        listing = self.client.get("/api/iam/accounts/")
        self.assertEqual(listing.status_code, 200)
        positions = self.client.get("/api/iam/positions/")
        self.assertEqual(positions.status_code, 200)

        creation = self.client.post(
            "/api/iam/accounts/",
            {"username": "root.created.member", "position_code": "MEMBER"},
            format="json",
        )
        self.assertEqual(creation.status_code, 201)
        created = User.objects.get(username="root.created.member")
        self.assertFalse(created.is_platform_super_admin)
        self.assertTrue(CommitteeMembership.objects.filter(user=created).exists())
        self.assertFalse(MembershipRole.objects.filter(membership__user=super_admin).exists())

    def test_member_cannot_list_committee_accounts(self):
        self._as(self.member)
        response = self.client.get("/api/iam/accounts/")
        self.assertEqual(response.status_code, 403)

    def test_deputy_can_view_accounts_but_cannot_create_them(self):
        self._as(self.deputy)
        listing = self.client.get("/api/iam/accounts/")
        self.assertEqual(listing.status_code, 200)
        creation = self.client.post(
            "/api/iam/accounts/",
            {"username": "new.person", "position_code": "MEMBER"},
            format="json",
        )
        self.assertEqual(creation.status_code, 403)

    def test_admin_can_list_accounts_without_exposing_credentials(self):
        self._as(self.admin)
        response = self.client.get("/api/iam/accounts/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["results"]), 3)
        serialized = str(response.json())
        self.assertNotIn("'password':", serialized)
        self.assertNotIn("session_version", serialized)
        self.assertEqual(
            set(response.json()["results"][0]),
            {"user_id", "username", "account_is_active", "must_change_password"},
        )
        self.assertNotIn("position", serialized)
        self.assertNotIn("membership_status", serialized)
        self.assertNotIn("roles", serialized)

    def test_admin_can_create_deputy_admin_but_cannot_appoint_admin(self):
        self._as(self.admin)
        deactivate = self.client.post(
            f"/api/iam/accounts/{self.deputy.pk}/deactivate/", {"end_reason": "RESIGNATION"}, format="json"
        )
        self.assertEqual(deactivate.status_code, 200)

        deputy_response = self.client.post(
            "/api/iam/accounts/",
            {"username": "new.deputy", "position_code": "DEPUTY_CHAIR"},
            format="json",
        )
        self.assertEqual(deputy_response.status_code, 201)
        self.assertEqual(set(deputy_response.json()["member"]), {"user_id", "membership_id"})

        admin_response = self.client.post(
            "/api/iam/accounts/",
            {"username": "new.committee.admin", "position_code": "GOV_COORDINATOR"},
            format="json",
        )
        self.assertEqual(admin_response.status_code, 403)
        self.assertFalse(User.objects.filter(username="new.committee.admin").exists())

    def test_platform_super_admin_can_fill_only_three_admin_positions(self):
        super_admin = User.objects.create_user(
            username="platform.root",
            password="Strong-root-password-2026!",
            is_platform_super_admin=True,
        )
        self._as(super_admin)
        for username, position in [
            ("committee.admin2", "GOV_COORDINATOR"),
            ("committee.admin3", "DEPUTY_GOV_COORDINATOR"),
        ]:
            response = self.client.post(
                "/api/iam/accounts/",
                {"username": username, "position_code": position},
                format="json",
            )
            self.assertEqual(response.status_code, 201)
        extra = self.client.post(
            "/api/iam/accounts/",
            {"username": "committee.admin4", "position_code": "CHAIR"},
            format="json",
        )
        self.assertEqual(extra.status_code, 409)
        self.assertFalse(User.objects.filter(username="committee.admin4").exists())

    def test_admin_creates_account_membership_and_position_mapped_role_atomically(self):
        self._as(self.admin)
        response = self.client.post(
            "/api/iam/accounts/",
            {"username": "new.member", "position_code": "MEMBER"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        payload = response.json()
        self.assertTrue(payload["temporary_password"])
        self.assertEqual(set(payload["member"]), {"user_id", "membership_id"})
        self.assertEqual(User.objects.get(username="new.member").pk, payload["member"]["user_id"])
        self.assertTrue(CommitteeMembership.objects.filter(
            pk=payload["member"]["membership_id"], user_id=payload["member"]["user_id"],
            position__code="MEMBER", status="ACTIVE",
            role_assignments__role__code="MEMBER", role_assignments__revoked_at__isnull=True,
        ).exists())
        self.assertEqual(response["Cache-Control"], "no-store, private")
        self.assertTrue(AuditEvent.objects.filter(
            event_code="iam.account.created",
            actor=self.admin,
            target_type="account",
        ).exists())

        created = User.objects.get(username="new.member")
        self.assertTrue(created.must_change_password)
        self.assertTrue(created.check_password(payload["temporary_password"]))
        self.assertFalse(created.is_platform_super_admin)
        self.assertFalse(created.is_staff)
        self.assertFalse(created.is_superuser)

        listed = self.client.get("/api/iam/accounts/")
        self.assertEqual(listed.status_code, 200)
        self.assertNotIn("temporary_password", str(listed.json()))

    def test_client_cannot_choose_arbitrary_system_role_or_super_admin_flag(self):
        self._as(self.admin)
        response = self.client.post(
            "/api/iam/accounts/",
            {
                "username": "role.escalation",
                "position_code": "MEMBER",
                "role_code": "ADMIN",
                "is_platform_super_admin": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.filter(username="role.escalation").exists())

    def test_duplicate_username_is_rejected(self):
        self._as(self.admin)
        response = self.client.post(
            "/api/iam/accounts/",
            {"username": self.member.username, "position_code": "MEMBER"},
            format="json",
        )
        self.assertEqual(response.status_code, 409)

    def test_unknown_position_is_rejected(self):
        self._as(self.admin)
        response = self.client.post(
            "/api/iam/accounts/",
            {"username": "bad.position", "position_code": "PLATFORM_ADMIN"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.filter(username="bad.position").exists())

    def test_admin_can_reset_member_password_once_and_force_change(self):
        self._as(self.admin)
        target = User.objects.get(username=self.member.username)
        old_version = target.session_version
        response = self.client.post(
            f"/api/iam/accounts/{target.pk}/reset-password/", {}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["temporary_password"])
        self.assertTrue(payload["must_change_password"])
        self.assertEqual(response["Cache-Control"], "no-store, private")
        target.refresh_from_db()
        self.assertTrue(target.must_change_password)
        self.assertTrue(target.check_password(payload["temporary_password"]))
        self.assertEqual(target.session_version, old_version + 1)
        event = AuditEvent.objects.get(
            event_code="iam.account.password_reset", target_id=str(target.pk)
        )
        self.assertEqual(event.actor, self.admin)
        self.assertNotIn("temporary_password", event.metadata)


    @patch("apps.iam.views.record_event", side_effect=RuntimeError("audit store unavailable"))
    def test_password_reset_rolls_back_when_audit_write_fails(self, _record_event):
        self._as(self.admin)
        target = User.objects.get(username=self.member.username)
        old_session_version = target.session_version
        old_password = "Strong-member-password-2026!"
        with self.assertRaises(RuntimeError):
            self.client.post(
                f"/api/iam/accounts/{target.pk}/reset-password/", {}, format="json"
            )
        target.refresh_from_db()
        self.assertTrue(target.check_password(old_password))
        self.assertEqual(target.session_version, old_session_version)
        self.assertFalse(
            AuditEvent.objects.filter(
                event_code="iam.account.password_reset", target_id=str(target.pk)
            ).exists()
        )

    @patch("apps.iam.views.record_event", side_effect=RuntimeError("audit store unavailable"))
    def test_session_revocation_rolls_back_when_audit_write_fails(self, _record_event):
        self._as(self.admin)
        target = User.objects.get(username=self.member.username)
        old_session_version = target.session_version
        with self.assertRaises(RuntimeError):
            self.client.post(
                f"/api/iam/accounts/{target.pk}/revoke-sessions/", {}, format="json"
            )
        target.refresh_from_db()
        self.assertEqual(target.session_version, old_session_version)
        self.assertFalse(
            AuditEvent.objects.filter(
                event_code="iam.account.sessions_revoked", target_id=str(target.pk)
            ).exists()
        )

    def test_member_cannot_reset_another_members_password(self):
        self._as(self.member)
        target = User.objects.get(username=self.deputy.username)
        response = self.client.post(
            f"/api/iam/accounts/{target.pk}/reset-password/", {}, format="json"
        )
        self.assertEqual(response.status_code, 403)

    def test_admin_cannot_manage_another_admin_account(self):
        second_admin = User.objects.create_user(
            username="committee.admin2",
            password="Strong-admin-password-2026!",
        )
        self._membership(second_admin, "GOV_COORDINATOR", "ADMIN")
        self._as(self.admin)
        response = self.client.post(
            f"/api/iam/accounts/{second_admin.pk}/deactivate/", {"end_reason": "RESIGNATION"}, format="json"
        )
        self.assertEqual(response.status_code, 403)
        second_admin.refresh_from_db()
        self.assertTrue(second_admin.is_active)

    def test_platform_super_admin_can_manage_admin_but_last_active_admin_is_protected(self):
        super_admin = User.objects.create_user(
            username="platform.root",
            password="Strong-root-password-2026!",
            is_platform_super_admin=True,
        )
        self._as(super_admin)
        response = self.client.post(
            f"/api/iam/accounts/{self.admin.pk}/deactivate/", {"end_reason": "RESIGNATION"}, format="json"
        )
        self.assertEqual(response.status_code, 409)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

        second_admin = User.objects.create_user(
            username="committee.admin2",
            password="Strong-admin-password-2026!",
        )
        self._membership(second_admin, "GOV_COORDINATOR", "ADMIN")
        response = self.client.post(
            f"/api/iam/accounts/{self.admin.pk}/deactivate/", {"end_reason": "RESIGNATION"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.admin.refresh_from_db()
        self.assertFalse(self.admin.is_active)

    def test_deactivation_requires_a_valid_reason_and_other_requires_notes(self):
        self._as(self.admin)
        target = User.objects.get(username=self.member.username)

        missing = self.client.post(
            f"/api/iam/accounts/{target.pk}/deactivate/", {}, format="json"
        )
        self.assertEqual(missing.status_code, 400)
        self.assertTrue(target.is_active)

        invalid = self.client.post(
            f"/api/iam/accounts/{target.pk}/deactivate/",
            {"end_reason": "UNKNOWN"},
            format="json",
        )
        self.assertEqual(invalid.status_code, 400)

        other_without_notes = self.client.post(
            f"/api/iam/accounts/{target.pk}/deactivate/",
            {"end_reason": "OTHER"},
            format="json",
        )
        self.assertEqual(other_without_notes.status_code, 400)
        target.refresh_from_db()
        self.assertTrue(target.is_active)

    def test_other_end_reason_is_accepted_with_explanatory_notes(self):
        self._as(self.admin)
        target = User.objects.get(username=self.member.username)
        response = self.client.post(
            f"/api/iam/accounts/{target.pk}/deactivate/",
            {"end_reason": "OTHER", "end_notes": "A documented exceptional reason."},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        target.committee_membership.refresh_from_db()
        self.assertEqual(target.committee_membership.end_reason, "OTHER")
        self.assertEqual(
            target.committee_membership.end_notes,
            "A documented exceptional reason.",
        )

    def test_deactivation_persists_end_details_and_audits_them(self):
        self._as(self.admin)
        target = User.objects.get(username=self.member.username)
        response = self.client.post(
            f"/api/iam/accounts/{target.pk}/deactivate/",
            {
                "end_reason": "ADMINISTRATIVE_DECISION",
                "end_decision_number": "TR-2026-014",
                "end_approved_by_id": self.admin.pk,
                "end_approved_authority": "Qalyubia Committee Chair",
                "end_notes": "Approved committee decision.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 200)

        membership = target.committee_membership
        membership.refresh_from_db()
        self.assertEqual(membership.end_reason, "ADMINISTRATIVE_DECISION")
        self.assertEqual(membership.end_decision_number, "TR-2026-014")
        self.assertEqual(membership.end_approved_by, self.admin)
        self.assertEqual(membership.end_approved_authority, "Qalyubia Committee Chair")
        self.assertEqual(membership.end_notes, "Approved committee decision.")
        self.assertEqual(membership.ended_by, self.admin)
        self.assertIsNotNone(membership.ended_at)

        event = AuditEvent.objects.get(
            event_code="iam.account.deactivated", target_id=str(target.pk)
        )
        self.assertEqual(event.actor, self.admin)
        self.assertEqual(event.metadata["membership_end"]["reason"], "ADMINISTRATIVE_DECISION")
        self.assertEqual(event.metadata["membership_end"]["decision_number"], "TR-2026-014")

    @patch("apps.iam.views.record_event", side_effect=RuntimeError("audit store unavailable"))
    def test_membership_end_details_roll_back_when_audit_write_fails(self, _record_event):
        self._as(self.admin)
        target = User.objects.get(username=self.member.username)
        old_session_version = target.session_version
        with self.assertRaises(RuntimeError):
            self.client.post(
                f"/api/iam/accounts/{target.pk}/deactivate/",
                {"end_reason": "RESIGNATION", "end_notes": "Member resignation."},
                format="json",
            )
        target.refresh_from_db()
        target.committee_membership.refresh_from_db()
        self.assertTrue(target.is_active)
        self.assertEqual(target.session_version, old_session_version)
        self.assertEqual(target.committee_membership.status, CommitteeMembership.Status.ACTIVE)
        self.assertIsNone(target.committee_membership.ended_at)
        self.assertIsNone(target.committee_membership.end_reason)

    def test_deactivation_and_reactivation_update_membership_and_revoke_sessions(self):
        second_admin = User.objects.create_user(
            username="committee.admin2",
            password="Strong-admin-password-2026!",
        )
        self._membership(second_admin, "GOV_COORDINATOR", "ADMIN")
        self._as(second_admin)

        target = User.objects.get(username=self.member.username)
        old_version = target.session_version
        response = self.client.post(
            f"/api/iam/accounts/{target.pk}/deactivate/", {"end_reason": "RESIGNATION"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        target.refresh_from_db()
        membership = target.committee_membership
        self.assertFalse(target.is_active)
        self.assertEqual(membership.status, CommitteeMembership.Status.INACTIVE)
        self.assertEqual(target.session_version, old_version + 1)

        response = self.client.post(
            f"/api/iam/accounts/{target.pk}/activate/", {}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        target.refresh_from_db()
        membership.refresh_from_db()
        self.assertTrue(target.is_active)
        self.assertEqual(membership.status, CommitteeMembership.Status.ACTIVE)
        self.assertIsNone(membership.ended_at)
        self.assertIsNone(membership.end_reason)
        self.assertEqual(membership.end_decision_number, "")
        self.assertIsNone(membership.end_approved_by)
        self.assertEqual(membership.end_approved_authority, "")
        self.assertEqual(membership.end_notes, "")
        self.assertIsNone(membership.ended_by)
        self.assertEqual(target.session_version, old_version + 2)
        deactivation_event = AuditEvent.objects.get(
            event_code="iam.account.deactivated", target_id=str(target.pk), actor=second_admin
        )
        self.assertEqual(deactivation_event.metadata["membership_end"]["reason"], "RESIGNATION")
        self.assertTrue(AuditEvent.objects.filter(
            event_code="iam.account.activated", target_id=str(target.pk), actor=second_admin
        ).exists())
        self.assertTrue(AuditEvent.objects.filter(
            event_code="iam.account.activated", target_id=str(target.pk), actor=second_admin
        ).exists())

    def test_admin_can_revoke_member_sessions_and_audit_it(self):
        self._as(self.admin)
        target = User.objects.get(username=self.member.username)
        response = self.client.post(
            f"/api/iam/accounts/{target.pk}/revoke-sessions/", {}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        target.refresh_from_db()
        self.assertEqual(target.session_version, 2)
        event = AuditEvent.objects.get(
            event_code="iam.account.sessions_revoked", target_id=str(target.pk)
        )
        self.assertEqual(event.actor, self.admin)
        self.assertNotIn("password", str(event.metadata).lower())

    def test_positions_list_requires_view_permission_not_assign_permission(self):
        self._as(self.deputy)
        response = self.client.get("/api/iam/positions/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("CHAIR", [item["code"] for item in response.json()["results"]])
        create_response = self.client.post(
            "/api/iam/accounts/",
            {"username": "deputy.cannot.create", "position_code": "MEMBER"},
            format="json",
        )
        self.assertEqual(create_response.status_code, 403)
        self._as(self.member)
        response = self.client.get("/api/iam/positions/")
        self.assertEqual(response.status_code, 403)
        self._as(self.admin)
        response = self.client.get("/api/iam/positions/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("CHAIR", [item["code"] for item in response.json()["results"]])

    def test_admin_can_create_deputy_admin_but_cannot_appoint_admin(self):
        self._as(self.admin)
        deactivate = self.client.post(
            f"/api/iam/accounts/{self.deputy.pk}/deactivate/", {"end_reason": "RESIGNATION"}, format="json"
        )
        self.assertEqual(deactivate.status_code, 200)

        deputy_response = self.client.post(
            "/api/iam/accounts/",
            {"username": "new.deputy", "position_code": "DEPUTY_CHAIR"},
            format="json",
        )
        self.assertEqual(deputy_response.status_code, 201)
        self.assertEqual(set(deputy_response.json()["member"]), {"user_id", "membership_id"})

        admin_response = self.client.post(
            "/api/iam/accounts/",
            {"username": "new.committee.admin", "position_code": "GOV_COORDINATOR"},
            format="json",
        )
        self.assertEqual(admin_response.status_code, 403)
        self.assertFalse(User.objects.filter(username="new.committee.admin").exists())

    def test_platform_super_admin_can_fill_only_three_admin_positions(self):
        super_admin = User.objects.create_user(
            username="platform.root",
            password="Strong-root-password-2026!",
            is_platform_super_admin=True,
        )
        self._as(super_admin)
        for username, position in [
            ("committee.admin2", "GOV_COORDINATOR"),
            ("committee.admin3", "DEPUTY_GOV_COORDINATOR"),
        ]:
            response = self.client.post(
                "/api/iam/accounts/",
                {"username": username, "position_code": position},
                format="json",
            )
            self.assertEqual(response.status_code, 201)
        extra = self.client.post(
            "/api/iam/accounts/",
            {"username": "committee.admin4", "position_code": "CHAIR"},
            format="json",
        )
        self.assertEqual(extra.status_code, 409)
        self.assertFalse(User.objects.filter(username="committee.admin4").exists())

    def test_admin_cannot_manage_another_admin_account(self):
        second_admin = User.objects.create_user(
            username="committee.admin2",
            password="Strong-admin-password-2026!",
        )
        self._membership(second_admin, "GOV_COORDINATOR", "ADMIN")
        self._as(self.admin)
        response = self.client.post(
            f"/api/iam/accounts/{second_admin.pk}/deactivate/", {"end_reason": "RESIGNATION"}, format="json"
        )
        self.assertEqual(response.status_code, 403)
        second_admin.refresh_from_db()
        self.assertTrue(second_admin.is_active)

    def test_platform_super_admin_can_manage_admin_but_last_active_admin_is_protected(self):
        super_admin = User.objects.create_user(
            username="platform.root",
            password="Strong-root-password-2026!",
            is_platform_super_admin=True,
        )
        self._as(super_admin)
        response = self.client.post(
            f"/api/iam/accounts/{self.admin.pk}/deactivate/", {"end_reason": "RESIGNATION"}, format="json"
        )
        self.assertEqual(response.status_code, 409)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

        second_admin = User.objects.create_user(
            username="committee.admin2",
            password="Strong-admin-password-2026!",
        )
        self._membership(second_admin, "GOV_COORDINATOR", "ADMIN")
        response = self.client.post(
            f"/api/iam/accounts/{self.admin.pk}/deactivate/", {"end_reason": "RESIGNATION"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.admin.refresh_from_db()
        self.assertFalse(self.admin.is_active)


    def test_admin_changes_member_role_and_revokes_all_active_individual_grants(self):
        permission = Permission.objects.get(code="training.attendance.manage")
        grant = MembershipPermissionGrant.objects.create(
            membership=self.member.committee_membership,
            permission=permission,
            effect=MembershipPermissionGrant.Effect.ALLOW,
            reason="Temporary operational support",
            granted_by=self.admin,
        )
        self._as(self.admin)

        response = self.client.post(
            f"/api/iam/accounts/{self.member.pk}/change-role/",
            {"role_code": "DEPUTY_ADMIN"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["previous_role"], "MEMBER")
        self.assertEqual(payload["current_role"], "DEPUTY_ADMIN")
        self.assertEqual(payload["revoked_individual_grants_count"], 1)
        self.assertEqual(payload["member"]["roles"], ["DEPUTY_ADMIN"])
        self.assertEqual(payload["member"]["position"]["code"], "MEMBER")

        assignments = MembershipRole.objects.filter(membership=self.member.committee_membership)
        self.assertEqual(assignments.filter(revoked_at__isnull=True).count(), 1)
        self.assertEqual(assignments.filter(revoked_at__isnull=True).get().role.code, "DEPUTY_ADMIN")
        old_assignment = assignments.get(role__code="MEMBER")
        self.assertIsNotNone(old_assignment.revoked_at)
        self.assertEqual(old_assignment.revoked_by, self.admin)

        grant.refresh_from_db()
        self.assertIsNotNone(grant.revoked_at)
        self.assertEqual(grant.revoked_by, self.admin)
        grant_event = AuditEvent.objects.get(
            event_code="iam.permission_grant.revoked",
            target_id=str(grant.pk),
        )
        self.assertEqual(grant_event.actor, self.admin)
        self.assertEqual(grant_event.metadata["revocation_reason"], "role_changed")
        role_event = AuditEvent.objects.get(
            event_code="iam.membership.role_changed",
            target_id=str(self.member.committee_membership.pk),
        )
        self.assertEqual(role_event.actor, self.admin)
        self.assertEqual(role_event.metadata["old_role_code"], "MEMBER")
        self.assertEqual(role_event.metadata["new_role_code"], "DEPUTY_ADMIN")

    def test_committee_admin_cannot_change_own_role_or_assign_admin(self):
        self._as(self.admin)
        self_change = self.client.post(
            f"/api/iam/accounts/{self.admin.pk}/change-role/",
            {"role_code": "MEMBER"},
            format="json",
        )
        self.assertEqual(self_change.status_code, 403)

        promote = self.client.post(
            f"/api/iam/accounts/{self.member.pk}/change-role/",
            {"role_code": "ADMIN"},
            format="json",
        )
        self.assertEqual(promote.status_code, 403)
        self.assertEqual(self.member.committee_membership.role_assignments.filter(revoked_at__isnull=True).get().role.code, "MEMBER")

    def test_committee_admin_cannot_change_an_admin_membership_role(self):
        second_admin = User.objects.create_user(
            username="committee.admin2",
            password="Strong-admin-password-2026!",
        )
        self._membership(second_admin, "GOV_COORDINATOR", "ADMIN")
        self._as(self.admin)

        response = self.client.post(
            f"/api/iam/accounts/{second_admin.pk}/change-role/",
            {"role_code": "MEMBER"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_platform_super_admin_can_assign_admin_role_without_changing_position(self):
        super_admin = User.objects.create_user(
            username="platform.root",
            password="Strong-root-password-2026!",
            is_platform_super_admin=True,
        )
        self._as(super_admin)

        response = self.client.post(
            f"/api/iam/accounts/{self.member.pk}/change-role/",
            {"role_code": "ADMIN"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["member"]["roles"], ["ADMIN"])
        self.assertEqual(response.json()["member"]["position"]["code"], "MEMBER")

    def test_deputy_cannot_change_member_roles(self):
        self._as(self.deputy)
        response = self.client.post(
            f"/api/iam/accounts/{self.member.pk}/change-role/",
            {"role_code": "MEMBER"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_role_change_is_atomic_when_audit_write_fails(self):
        self._as(self.admin)
        with patch("apps.iam.views.record_event", side_effect=RuntimeError("audit store unavailable")):
            with self.assertRaises(RuntimeError):
                self.client.post(
                    f"/api/iam/accounts/{self.member.pk}/change-role/",
                    {"role_code": "DEPUTY_ADMIN"},
                    format="json",
                )

        assignments = MembershipRole.objects.filter(membership=self.member.committee_membership)
        self.assertEqual(assignments.filter(revoked_at__isnull=True).count(), 1)
        self.assertEqual(assignments.filter(revoked_at__isnull=True).get().role.code, "MEMBER")
