import queue
from threading import Thread
from unittest.mock import patch

from django.db import connections, transaction
from django.test import TransactionTestCase, skipUnlessDBFeature
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.iam.models import CommitteeMembership, MembershipRole, OrganizationalPosition, Role


@skipUnlessDBFeature("has_select_for_update")
class LastAdminConcurrencyTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        self.super_admin = User.objects.create_user(
            username="platform.root",
            password="Strong-root-password-2026!",
            is_platform_super_admin=True,
        )
        self.admin_users = []
        self.admin_role, _ = Role.objects.get_or_create(
            code="ADMIN",
            defaults={
                "name_ar": "Admin",
                "name_en": "Admin",
                "is_system": True,
                "is_active": True,
            },
        )
        for code in ("CHAIR", "GOV_COORDINATOR", "DEPUTY_GOV_COORDINATOR"):
            OrganizationalPosition.objects.get_or_create(
                code=code,
                defaults={
                    "name_ar": code,
                    "name_en": code,
                    "sort_order": 1,
                    "is_active": True,
                },
            )

        for username, position_code in (
            ("committee.admin.one", "CHAIR"),
            ("committee.admin.two", "GOV_COORDINATOR"),
        ):
            user = User.objects.create_user(
                username=username,
                password="Strong-admin-password-2026!",
            )
            position = OrganizationalPosition.objects.get(code=position_code)
            membership = CommitteeMembership.objects.create(
                user=user,
                position=position,
                status=CommitteeMembership.Status.ACTIVE,
            )
            MembershipRole.objects.create(
                membership=membership,
                role=self.admin_role,
                assigned_by=self.super_admin,
            )
            self.admin_users.append(user)

    def test_two_concurrent_admin_deactivations_cannot_remove_both_admins(self):
        ready_to_lock = queue.Queue()
        statuses = queue.Queue()
        errors = queue.Queue()

        from apps.iam.views import lock_admin_position_rows as original_lock

        def signal_then_lock():
            ready_to_lock.put(True)
            return original_lock()

        def deactivate(user_id):
            try:
                client = APIClient()
                client.force_authenticate(user=self.super_admin)
                response = client.post(
                    f"/api/iam/accounts/{user_id}/deactivate/",
                    {"end_reason": "RESIGNATION"},
                    format="json",
                )
                statuses.put(response.status_code)
            except Exception as exc:  # surfaced in the test thread
                errors.put(exc)
            finally:
                # Close thread-local database sessions before test DB teardown.
                connections.close_all()

        with patch(
            "apps.iam.views.lock_admin_position_rows",
            side_effect=signal_then_lock,
        ):
            with transaction.atomic():
                # Hold the shared lock rows until both requests have reached the
                # lock boundary, ensuring the two deactivations overlap.
                list(
                    OrganizationalPosition.objects.select_for_update()
                    .filter(
                        code__in=(
                            "CHAIR",
                            "GOV_COORDINATOR",
                            "DEPUTY_GOV_COORDINATOR",
                        )
                    )
                    .order_by("code")
                )
                threads = [
                    Thread(target=deactivate, args=(user.pk,))
                    for user in self.admin_users
                ]
                for thread in threads:
                    thread.start()
                ready_to_lock.get(timeout=10)
                ready_to_lock.get(timeout=10)

        for thread in threads:
            thread.join(timeout=15)
            self.assertFalse(thread.is_alive(), "Concurrent request did not finish.")

        if not errors.empty():
            raise errors.get()

        result_codes = sorted((statuses.get(timeout=2), statuses.get(timeout=2)))
        self.assertEqual(result_codes, [200, 409])

        active_admin_count = CommitteeMembership.objects.filter(
            status=CommitteeMembership.Status.ACTIVE,
            user__is_active=True,
            role_assignments__revoked_at__isnull=True,
            role_assignments__role__code="ADMIN",
            role_assignments__role__is_active=True,
        ).distinct().count()
        self.assertEqual(active_admin_count, 1)
