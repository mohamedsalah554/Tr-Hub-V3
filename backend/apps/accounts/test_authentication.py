from django.test import TestCase, Client
from django.urls import reverse

from apps.accounts.models import User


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

    def test_login_requires_csrf(self):
        response = self.client.post(
            "/api/accounts/login/",
            data={"username": "test.member", "password": "Strong-test-password-123"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)

    def test_login_with_username_and_password(self):
        headers = self.csrf_headers()
        response = self.client.post(
            "/api/accounts/login/",
            data={"username": "test.member", "password": "Strong-test-password-123"},
            content_type="application/json",
            **headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["user"]["username"], "test.member")

    def test_invalid_password_is_rejected(self):
        headers = self.csrf_headers()
        response = self.client.post(
            "/api/accounts/login/",
            data={"username": "test.member", "password": "wrong-password"},
            content_type="application/json",
            **headers,
        )
        self.assertEqual(response.status_code, 400)

    def test_current_user_requires_authentication(self):
        response = self.client.get("/api/accounts/me/")
        self.assertEqual(response.status_code, 403)

    def test_logout_clears_session(self):
        headers = self.csrf_headers()
        self.client.post(
            "/api/accounts/login/",
            data={"username": "test.member", "password": "Strong-test-password-123"},
            content_type="application/json",
            **headers,
        )
        headers = self.csrf_headers()
        response = self.client.post("/api/accounts/logout/", **headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get("/api/accounts/me/").status_code, 403)
