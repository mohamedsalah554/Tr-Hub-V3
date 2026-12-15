from django.conf import settings
from django.test import SimpleTestCase


class FoundationConfigurationTests(SimpleTestCase):
    def test_arabic_is_the_default_language(self):
        self.assertEqual(settings.LANGUAGE_CODE, "ar")

    def test_english_is_available(self):
        self.assertIn(("en", "English"), settings.LANGUAGES)

    def test_cairo_is_the_project_timezone(self):
        self.assertEqual(settings.TIME_ZONE, "Africa/Cairo")

    def test_foundation_app_is_installed(self):
        self.assertIn("apps.foundation.apps.FoundationConfig", settings.INSTALLED_APPS)
