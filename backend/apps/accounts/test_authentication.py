from unittest.mock import patch

from django.test import Client, TestCase
from django.contrib.auth import SESSION_KEY
from django.contrib.sessions.models import Session

from apps.accounts.models import User
from apps.auditlog.models import AuditEvent


class SessionAuthenticationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="test.member",
            password="Strong-test-password-123",
        )
        self.client = Client(enforce_csrf_checks=True)

    def csrf_headers(self):
        response = self.client.get("/api/accounts/csrf/")
        self.assertEqual(response.status_code, 200)
        return {"HTTP_X_CSRFTOKEN": self.client.cookies["csrftoken"].value}

    def login(self, username="test.member", password="Strong-test-password-123"):
        headers = self.csrf_headers()
        return self.client.post(
            "/api/accounts/login/",
            data={"username": username, "password": password},
            content_type="application/json",
            **headers,
        )

    def test_login_requires_csrf(self):
        response = self.client.post(
            "/api/accounts/login/",
            data={"username": "test.member", "password": "Strong-test-password-123"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)

    def test_login_with_username_and_password(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["user"]["username"], "test.member")
        self.assertEqual(self.client.get("/api/accounts/me/").status_code, 200)
        self.assertTrue(AuditEvent.objects.filter(event_code="auth.login.succeeded", actor=self.user).exists())


    @patch("apps.accounts.views.record_event", side_effect=RuntimeError("audit store unavailable"))
    def test_login_session_is_not_committed_when_audit_write_fails(self, _record_event):
        sessions_before = Session.objects.count()
        with self.assertRaises(RuntimeError):
            self.login()
        self.assertFalse(self.client.session.get(SESSION_KEY))
        self.assertEqual(Session.objects.count(), sessions_before)
        self.assertFalse(
            AuditEvent.objects.filter(
                event_code="auth.login.succeeded", actor=self.user
            ).exists()
        )

    def test_invalid_password_is_rejected(self):
        response = self.login(password="wrong-password")
        self.assertEqual(response.status_code, 400)

    def test_inactive_user_cannot_login(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        response = self.login()
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.get("/api/accounts/me/").status_code, 403)

    def test_non_string_credentials_are_rejected(self):
        response = self.login(username=["unexpected"])
        self.assertEqual(response.status_code, 400)

    def test_current_user_requires_authentication(self):
        response = self.client.get("/api/accounts/me/")
        self.assertEqual(response.status_code, 403)

    def test_login_rotates_session_key(self):
        self.client.get("/api/accounts/csrf/")
        self.client.session["pre_login_marker"] = "anonymous-session"
        self.client.session.save()
        previous_session_key = self.client.session.session_key

        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(self.client.session.session_key, previous_session_key)
        self.assertEqual(self.client.session.get(SESSION_KEY), str(self.user.pk))

    def test_logout_clears_session(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)

        headers = self.csrf_headers()
        response = self.client.post("/api/accounts/logout/", **headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get("/api/accounts/me/").status_code, 403)
        self.assertTrue(AuditEvent.objects.filter(event_code="auth.logout", actor=self.user).exists())

    def test_logout_requires_csrf(self):
        self.assertEqual(self.login().status_code, 200)
        response = self.client.post("/api/accounts/logout/")
        self.assertEqual(response.status_code, 403)
