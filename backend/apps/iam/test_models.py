from django.db import IntegrityError, transaction
from django.test import TestCase

from apps.accounts.models import User
from apps.iam.models import (
    CommitteeMembership,
    MembershipPermissionGrant,
    MembershipRole,
    OrganizationalPosition,
    Permission,
    Role,
    RolePermission,
)


class IamModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="iam.member",
            password="Strong-test-password-123",
        )
        self.admin = User.objects.create_user(
            username="iam.admin",
            password="Strong-test-password-123",
        )
        self.position, _ = OrganizationalPosition.objects.get_or_create(
            code="MEMBER",
            defaults={"name_ar": "عضو", "name_en": "Member", "sort_order": 5},
        )
        self.membership = CommitteeMembership.objects.create(
            user=self.user,
            position=self.position,
        )
        self.role, _ = Role.objects.get_or_create(
            code="MEMBER",
            defaults={"name_ar": "عضو", "name_en": "Member"},
        )
        self.permission, _ = Permission.objects.get_or_create(
            code="planning.projects.view",
            defaults={
                "module": "planning",
                "action": "view",
                "name_ar": "عرض المشروعات",
                "name_en": "View projects",
            },
        )

    def test_one_membership_per_user(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                CommitteeMembership.objects.create(
                    user=self.user,
                    position=self.position,
                )

    def test_only_one_active_role_can_be_assigned_to_membership(self):
        admin_role, _ = Role.objects.get_or_create(
            code="ADMIN",
            defaults={"name_ar": "مسؤول", "name_en": "Admin"},
        )
        MembershipRole.objects.create(membership=self.membership, role=self.role)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MembershipRole.objects.create(membership=self.membership, role=admin_role)
        self.assertEqual(self.membership.role_assignments.filter(revoked_at__isnull=True).count(), 1)

    def test_duplicate_active_role_assignment_is_rejected(self):
        MembershipRole.objects.create(membership=self.membership, role=self.role)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MembershipRole.objects.create(membership=self.membership, role=self.role)

    def test_revoked_role_can_be_reassigned(self):
        assignment = MembershipRole.objects.create(
            membership=self.membership,
            role=self.role,
        )
        from django.utils import timezone
        assignment.revoked_at = timezone.now()
        assignment.save(update_fields=["revoked_at"])
        MembershipRole.objects.create(membership=self.membership, role=self.role)
        self.assertEqual(self.membership.role_assignments.count(), 2)

    def test_role_permission_pair_is_unique(self):
        RolePermission.objects.create(role=self.role, permission=self.permission, reason="Approved test customization")
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                RolePermission.objects.create(role=self.role, permission=self.permission, reason="Duplicate customization.")

    def test_member_grant_requires_reason(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MembershipPermissionGrant.objects.create(
                    membership=self.membership,
                    permission=self.permission,
                    effect=MembershipPermissionGrant.Effect.ALLOW,
                    reason="",
                    granted_by=self.admin,
                )

    def test_only_one_active_member_grant_per_permission(self):
        MembershipPermissionGrant.objects.create(
            membership=self.membership,
            permission=self.permission,
            effect=MembershipPermissionGrant.Effect.ALLOW,
            reason="Assigned project responsibility",
            granted_by=self.admin,
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MembershipPermissionGrant.objects.create(
                    membership=self.membership,
                    permission=self.permission,
                    effect=MembershipPermissionGrant.Effect.DENY,
                    reason="Duplicate active grant",
                    granted_by=self.admin,
                )
