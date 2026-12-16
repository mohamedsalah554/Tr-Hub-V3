from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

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

    def test_multiple_active_members_can_share_member_position(self):
        first = CommitteeMembership.objects.create(user=self.create_user("member-one"), position=self.member)
        second = CommitteeMembership.objects.create(user=self.create_user("member-two"), position=self.member)
        self.assertIsNone(first.leadership_position_slot_id)
        self.assertIsNone(second.leadership_position_slot_id)

    def test_inactive_leadership_membership_releases_the_slot(self):
        former = CommitteeMembership.objects.create(user=self.create_user("former-chair"), position=self.chair)
        former.status = CommitteeMembership.Status.INACTIVE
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
