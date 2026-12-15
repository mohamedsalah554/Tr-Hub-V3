from django.conf import settings
from django.test import Client, SimpleTestCase


class FoundationConfigurationTests(SimpleTestCase):
    def test_arabic_is_the_default_language(self):
        self.assertEqual(settings.LANGUAGE_CODE, "ar")

    def test_english_is_available(self):
        self.assertIn(("en", "English"), settings.LANGUAGES)

    def test_cairo_is_the_project_timezone(self):
        self.assertEqual(settings.TIME_ZONE, "Africa/Cairo")

    def test_foundation_app_is_installed(self):
        self.assertIn("apps.foundation.apps.FoundationConfig", settings.INSTALLED_APPS)


class FoundationStatusApiTests(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_status_endpoint_returns_public_application_metadata(self):
        response = self.client.get("/api/foundation/status/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["application"], "TR Hub")
        self.assertEqual(response.json()["version"], "3.0.0")
        self.assertEqual(response.json()["status"], "operational")
        self.assertEqual(response.json()["default_language"], "ar")
        self.assertEqual(response.json()["supported_languages"], ["ar", "en"])
        self.assertEqual(response.json()["timezone"], "Africa/Cairo")
