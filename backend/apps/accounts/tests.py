from django.db import IntegrityError, transaction
from django.test import TestCase

from apps.accounts.models import User


class UserIdentityTests(TestCase):
    def test_email_is_optional(self):
        user = User.objects.create_user(
            username="member.one",
            password="a-strong-test-password",
        )
        self.assertEqual(user.email, "")

    def test_display_name_mirrors_username(self):
        user = User.objects.create_user(
            username="mohamed",
            password="a-strong-test-password",
        )
        self.assertEqual(user.display_name, "mohamed")

    def test_password_is_stored_as_a_hash(self):
        user = User.objects.create_user(
            username="secure.member",
            password="a-strong-test-password",
        )
        self.assertNotEqual(user.password, "a-strong-test-password")
        self.assertTrue(user.check_password("a-strong-test-password"))

    def test_only_one_platform_super_admin_can_exist(self):
        User.objects.create_user(
            username="platform.owner",
            password="a-strong-test-password",
            is_platform_super_admin=True,
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                User.objects.create_user(
                    username="second.owner",
                    password="another-strong-password",
                    is_platform_super_admin=True,
                )
