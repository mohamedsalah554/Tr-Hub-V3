from django.test import Client, TestCase
from rest_framework.throttling import AnonRateThrottle

# Keep the production login throttle enabled while avoiding shared-IP test exhaustion.
AnonRateThrottle.THROTTLE_RATES = {**AnonRateThrottle.THROTTLE_RATES, "anon": "1000/hour"}

from apps.accounts.models import User
from apps.accounts.security import (
    create_member_account,
    deactivate_user,
    reset_user_password_with_temporary_password,
    revoke_all_sessions,
)


class TemporaryPasswordLifecycleTests(TestCase):
    PASSWORD = "Original-strong-password-2026!"

    def setUp(self):
        self.user = User.objects.create_user(
            username="lifecycle.member",
            password=self.PASSWORD,
        )
        self.client = Client(enforce_csrf_checks=True)

    def _csrf(self, client=None):
        client = client or self.client
        response = client.get("/api/accounts/csrf/")
        self.assertEqual(response.status_code, 200)
        return client.cookies["csrftoken"].value

    def _login(self, client=None, password=None):
        client = client or self.client
        token = self._csrf(client)
        return client.post(
            "/api/accounts/login/",
            data={
                "username": self.user.username,
                "password": password or self.PASSWORD,
            },
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )

    def _change_password(self, client, current_password, new_password):
        token = self._csrf(client)
        return client.post(
            "/api/accounts/change-password/",
            data={
                "current_password": current_password,
                "new_password": new_password,
            },
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )

    def test_new_member_gets_random_temporary_password_and_forced_change(self):
        user, temporary_password = create_member_account("new.member")
        self.assertTrue(user.must_change_password)
        self.assertTrue(user.check_password(temporary_password))
        self.assertNotEqual(user.password, temporary_password)
        self.assertFalse(user.is_platform_super_admin)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_temporary_password_login_is_limited_to_password_change(self):
        user, temporary_password = create_member_account("forced.change")
        self.user = user
        response = self._login(password=temporary_password)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["user"]["must_change_password"])

        current_user = self.client.get("/api/accounts/me/")
        self.assertEqual(current_user.status_code, 200)
        self.assertTrue(current_user.json()["user"]["must_change_password"])

        blocked = self.client.get("/api/foundation/protected-resource/")
        self.assertEqual(blocked.status_code, 403)
        self.assertEqual(blocked.json()["code"], "PASSWORD_CHANGE_REQUIRED")

    def test_successful_password_change_keeps_current_session_and_updates_flag(self):
        user, temporary_password = create_member_account("change.now")
        self.user = user
        self.assertEqual(self._login(password=temporary_password).status_code, 200)

        response = self._change_password(
            self.client, temporary_password, "New-strong-password-2026!"
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["user"]["must_change_password"])

        user.refresh_from_db()
        self.assertFalse(user.must_change_password)
        self.assertTrue(user.check_password("New-strong-password-2026!"))
        self.assertEqual(self.client.get("/api/accounts/me/").status_code, 200)

    def test_password_change_invalidates_other_sessions(self):
        first_client = Client(enforce_csrf_checks=True)
        second_client = Client(enforce_csrf_checks=True)
        self._login(first_client)
        self._login(second_client)

        response = self._change_password(
            first_client, self.PASSWORD, "New-strong-password-2026!"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(first_client.get("/api/accounts/me/").status_code, 200)

        revoked = second_client.get("/api/accounts/me/")
        self.assertIn(revoked.status_code, (401, 403))

    def test_wrong_current_password_is_rejected(self):
        self._login()
        response = self._change_password(
            self.client, "wrong-current-password", "New-strong-password-2026!"
        )
        self.assertEqual(response.status_code, 400)
        self.assertTrue(self.user.check_password(self.PASSWORD))

    def test_temporary_password_reset_revokes_sessions_and_requires_change(self):
        self._login()
        _, temporary_password = reset_user_password_with_temporary_password(self.user)

        revoked = self.client.get("/api/accounts/me/")
        self.assertIn(revoked.status_code, (401, 403))

        self.user.refresh_from_db()
        self.assertTrue(self.user.must_change_password)
        self.assertTrue(self.user.check_password(temporary_password))

    def test_revoke_all_sessions_invalidates_existing_session(self):
        self._login()
        revoke_all_sessions(self.user)
        response = self.client.get("/api/accounts/me/")
        self.assertEqual(response.status_code, 401)

    def test_deactivation_disables_account_and_revokes_sessions(self):
        self._login()
        deactivate_user(self.user)
        response = self.client.get("/api/accounts/me/")
        self.assertIn(response.status_code, (401, 403))
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
