from django.test import SimpleTestCase

from apps.iam.catalog import (
    ADMIN_ONLY_RESTRICTED,
    NEVER_GRANTABLE,
    PERMISSIONS,
    POSITION_CODES,
    ROLE_CODES,
    permission_codes,
    validate_permission_codes,
)


class PermissionCatalogTests(SimpleTestCase):
    def test_catalog_has_unique_nonempty_codes(self):
        codes = permission_codes()
        self.assertTrue(codes)
        self.assertEqual(len(codes), len(set(codes)))
        self.assertTrue(all(code and (code.count(".") >= 2 or code == "reports.export") for code in codes))

    def test_every_permission_has_bilingual_labels_and_sensitivity_flag(self):
        for code, definition in PERMISSIONS.items():
            self.assertEqual(len(definition), 3, code)
            self.assertTrue(definition[0], code)
            self.assertTrue(definition[1], code)
            self.assertIsInstance(definition[2], bool, code)

    def test_only_approved_committee_roles_and_positions_are_defined(self):
        self.assertEqual(ROLE_CODES, ("ADMIN", "DEPUTY_ADMIN", "MEMBER"))
        self.assertEqual(len(POSITION_CODES), 5)
        self.assertNotIn("SUPER_ADMIN", ROLE_CODES)

    def test_restricted_codes_exist_in_catalog(self):
        self.assertTrue(ADMIN_ONLY_RESTRICTED.issubset(PERMISSIONS.keys()))

    def test_audit_delete_is_never_grantable(self):
        self.assertEqual(NEVER_GRANTABLE, frozenset({"auditlog.records.delete"}))
        with self.assertRaises(ValueError):
            validate_permission_codes(["auditlog.records.delete"])

    def test_unknown_permission_codes_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_permission_codes(["members.profile.view", "iam.root.access"])

    def test_known_permission_codes_are_accepted(self):
        validate_permission_codes(["members.profile.view_own", "reports.export"])
