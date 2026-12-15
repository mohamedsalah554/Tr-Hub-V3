from django.db import IntegrityError, transaction
from django.test import TestCase

from apps.accounts.models import User


class UserIdentityTests(TestCase):
    def test_user_model_has_no_email_field(self):
        field_names = {field.name for field in User._meta.get_fields()}
        self.assertNotIn("email", field_names)

    def test_user_can_be_created_with_username_and_password_only(self):
        user = User.objects.create_user(
            username="member.one",
            password="a-strong-test-password",
        )
        self.assertEqual(user.username, "member.one")
        self.assertTrue(user.check_password("a-strong-test-password"))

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


from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError


class BootstrapSuperAdminCommandTests(TestCase):
    @patch("apps.accounts.management.commands.bootstrap_super_admin.getpass")
    @patch("builtins.input", return_value="owner.account")
    def test_prompts_for_username_and_creates_active_platform_admin(
        self, mocked_input, mocked_getpass
    ):
        mocked_getpass.side_effect = ["A-strong-test-password-2026!", "A-strong-test-password-2026!"]
        output = StringIO()

        call_command("bootstrap_super_admin", stdout=output)

        user = User.objects.get(username="owner.account")
        self.assertTrue(user.is_platform_super_admin)
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        mocked_input.assert_called_once_with("Username: ")
        self.assertIn("created successfully", output.getvalue())

    @patch("builtins.input", return_value="   ")
    def test_rejects_empty_username(self, mocked_input):
        with self.assertRaises(CommandError):
            call_command("bootstrap_super_admin")

    @patch("builtins.input", return_value="another.owner")
    def test_refuses_second_platform_super_admin(self, mocked_input):
        User.objects.create_user(
            username="first.owner",
            password="A-strong-test-password-2026!",
            is_platform_super_admin=True,
        )
        with self.assertRaises(CommandError):
            call_command("bootstrap_super_admin")
