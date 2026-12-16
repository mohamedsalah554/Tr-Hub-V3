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

    def create_user(self, username):
        return get_user_model().objects.create_user(username=username, password="test-password")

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
