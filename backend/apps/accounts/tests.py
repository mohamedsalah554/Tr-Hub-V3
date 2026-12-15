from django.test import TestCase
from apps.accounts.models import User

class UserIdentityTests(TestCase):
    def test_email_is_optional(self):
        user = User.objects.create_user(username="member.one", password="a-strong-test-password")
        self.assertEqual(user.email, "")

    def test_display_name_mirrors_username(self):
        user = User.objects.create_user(username="mohamed", password="a-strong-test-password")
        self.assertEqual(user.display_name, "mohamed")
