from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from apps.iam.models import CommitteeMembership, OrganizationalPosition


class LeadershipPositionUniquenessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # The catalog migration seeds these positions; reuse them rather than
        # creating duplicate catalog rows in the test database.
        cls.chair = OrganizationalPosition.objects.get(code="CHAIR")
        cls.member = OrganizationalPosition.objects.get(code="MEMBER")

    def create_user(self, username, is_active=True):
        return get_user_model().objects.create_user(
            username=username, password="test-password", is_active=is_active
        )

    def test_only_one_active_membership_can_hold_each_leadership_position(self):
        CommitteeMembership.objects.create(user=self.create_user("chair-one"), position=self.chair)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                CommitteeMembership.objects.create(user=self.create_user("chair-two"), position=self.chair)

    def test_each_of_the_four_leadership_positions_has_one_active_holder(self):
        for index, code in enumerate(
            ("CHAIR", "DEPUTY_CHAIR", "GOV_COORDINATOR", "DEPUTY_GOV_COORDINATOR")
        ):
            with self.subTest(position=code):
                position = OrganizationalPosition.objects.get(code=code)
                CommitteeMembership.objects.create(
                    user=self.create_user(f"leader-{index}-one"), position=position
                )
                with self.assertRaises(IntegrityError):
                    with transaction.atomic():
                        CommitteeMembership.objects.create(
                            user=self.create_user(f"leader-{index}-two"), position=position
                        )

    def test_multiple_active_members_can_share_member_position(self):
        first = CommitteeMembership.objects.create(user=self.create_user("member-one"), position=self.member)
        second = CommitteeMembership.objects.create(user=self.create_user("member-two"), position=self.member)
        self.assertIsNone(first.leadership_position_slot_id)
        self.assertIsNone(second.leadership_position_slot_id)

    def test_inactive_leadership_membership_releases_the_slot(self):
        former = CommitteeMembership.objects.create(user=self.create_user("former-chair"), position=self.chair)
        former.status = CommitteeMembership.Status.INACTIVE
        former.ended_at = timezone.now()
        former.end_reason = "OTHER"
        former.end_notes = "Test membership end."
        former.save()
        replacement = CommitteeMembership.objects.create(
            user=self.create_user("new-chair"), position=self.chair
        )
        self.assertIsNone(former.leadership_position_slot_id)
        self.assertEqual(replacement.leadership_position_slot_id, self.chair.pk)

    def test_inactive_account_cannot_occupy_a_leadership_slot(self):
        inactive_user = self.create_user("inactive-chair", is_active=False)
        membership = CommitteeMembership.objects.create(user=inactive_user, position=self.chair)
        self.assertIsNone(membership.leadership_position_slot_id)
        self.assertFalse(membership.is_access_active)

    def test_deactivating_account_alone_releases_slot_automatically(self):
        user = self.create_user("account-chair")
        membership = CommitteeMembership.objects.create(user=user, position=self.chair)
        user.is_active = False
        user.save(update_fields=["is_active"])
        membership.refresh_from_db()
        self.assertIsNone(membership.leadership_position_slot_id)
        self.assertEqual(membership.status, CommitteeMembership.Status.ACTIVE)
        self.assertFalse(membership.is_access_active)

    def test_reactivating_account_alone_restores_slot_automatically(self):
        user = self.create_user("reactivated-chair", is_active=False)
        membership = CommitteeMembership.objects.create(user=user, position=self.chair)
        user.is_active = True
        user.save(update_fields=["is_active"])
        membership.refresh_from_db()
        self.assertEqual(membership.leadership_position_slot_id, self.chair.pk)
        self.assertEqual(membership.status, CommitteeMembership.Status.ACTIVE)
        self.assertTrue(membership.is_access_active)

    def test_reactivation_succeeds_when_another_user_occupies_the_seat(self):
        waiting_user = self.create_user("waiting-chair", is_active=False)
        waiting_membership = CommitteeMembership.objects.create(
            user=waiting_user, position=self.chair
        )
        current_holder = self.create_user("current-chair")
        CommitteeMembership.objects.create(user=current_holder, position=self.chair)

        waiting_user.is_active = True
        waiting_user.save(update_fields=["is_active"])

        waiting_user.refresh_from_db()
        waiting_membership.refresh_from_db()
        self.assertTrue(waiting_user.is_active)
        self.assertIsNone(waiting_membership.leadership_position_slot_id)
        self.assertEqual(waiting_membership.status, CommitteeMembership.Status.ACTIVE)

    def test_reactivating_membership_does_not_take_an_occupied_seat(self):
        former_user = self.create_user("former-chair-reactivation")
        former = CommitteeMembership.objects.create(user=former_user, position=self.chair)
        former.status = CommitteeMembership.Status.INACTIVE
        former.ended_at = timezone.now()
        former.end_reason = "OTHER"
        former.end_notes = "Test membership end."
        former.save()

        current_holder = CommitteeMembership.objects.create(
            user=self.create_user("current-chair-holder"), position=self.chair
        )

        former.status = CommitteeMembership.Status.ACTIVE
        former.ended_at = None
        former.end_reason = None
        former.end_notes = ""
        former.save()
        former.refresh_from_db()
        current_holder.refresh_from_db()

        self.assertEqual(former.status, CommitteeMembership.Status.ACTIVE)
        self.assertIsNone(former.leadership_position_slot_id)
        self.assertEqual(current_holder.leadership_position_slot_id, self.chair.pk)

    def test_reactivated_membership_can_be_updated_without_reclaiming_occupied_seat(self):
        former_user = self.create_user("former-chair-followup")
        former = CommitteeMembership.objects.create(user=former_user, position=self.chair)
        former.status = CommitteeMembership.Status.INACTIVE
        former.ended_at = timezone.now()
        former.end_reason = "OTHER"
        former.end_notes = "Test membership end."
        former.save()

        current_holder = CommitteeMembership.objects.create(
            user=self.create_user("current-chair-followup"), position=self.chair
        )

        former.status = CommitteeMembership.Status.ACTIVE
        former.ended_at = None
        former.end_reason = None
        former.end_notes = ""
        former.save()
        former.refresh_from_db()
        self.assertIsNone(former.leadership_position_slot_id)

        # A normal subsequent model save must not try to steal the occupied seat.
        former.ended_at = None
        former.save()
        former.refresh_from_db()
        current_holder.refresh_from_db()
        self.assertIsNone(former.leadership_position_slot_id)
        self.assertEqual(current_holder.leadership_position_slot_id, self.chair.pk)

    def test_reactivation_cannot_move_membership_into_an_occupied_leadership_seat(self):
        waiting_user = self.create_user("waiting-member-to-chair")
        waiting = CommitteeMembership.objects.create(user=waiting_user, position=self.member)
        waiting.status = CommitteeMembership.Status.INACTIVE
        waiting.ended_at = timezone.now()
        waiting.end_reason = "OTHER"
        waiting.end_notes = "Test membership end."
        waiting.save()

        current_holder = CommitteeMembership.objects.create(
            user=self.create_user("occupied-chair-position"), position=self.chair
        )

        waiting.position = self.chair
        waiting.status = CommitteeMembership.Status.ACTIVE
        waiting.ended_at = None
        waiting.end_reason = None
        waiting.end_notes = ""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                waiting.save()

        current_holder.refresh_from_db()
        self.assertEqual(current_holder.leadership_position_slot_id, self.chair.pk)

    def test_queryset_membership_status_update_releases_the_seat(self):
        former = CommitteeMembership.objects.create(
            user=self.create_user("bulk-former-chair"), position=self.chair
        )
        CommitteeMembership.objects.filter(pk=former.pk).update(
            status=CommitteeMembership.Status.INACTIVE,
            ended_at=timezone.now(),
            end_reason="OTHER",
            end_notes="Test membership end.",
        )
        former.refresh_from_db()
        replacement = CommitteeMembership.objects.create(
            user=self.create_user("bulk-new-chair"), position=self.chair
        )
        self.assertIsNone(former.leadership_position_slot_id)
        self.assertEqual(replacement.leadership_position_slot_id, self.chair.pk)

    def test_queryset_position_update_releases_the_leadership_seat(self):
        membership = CommitteeMembership.objects.create(
            user=self.create_user("moved-chair"), position=self.chair
        )
        CommitteeMembership.objects.filter(pk=membership.pk).update(position=self.member)
        membership.refresh_from_db()
        replacement = CommitteeMembership.objects.create(
            user=self.create_user("replacement-chair"), position=self.chair
        )
        self.assertIsNone(membership.leadership_position_slot_id)
        self.assertEqual(replacement.leadership_position_slot_id, self.chair.pk)

    def test_queryset_account_deactivation_releases_the_seat(self):
        user = self.create_user("bulk-account-chair")
        membership = CommitteeMembership.objects.create(user=user, position=self.chair)
        get_user_model().objects.filter(pk=user.pk).update(is_active=False)
        membership.refresh_from_db()
        self.assertIsNone(membership.leadership_position_slot_id)
        self.assertEqual(membership.status, CommitteeMembership.Status.ACTIVE)
