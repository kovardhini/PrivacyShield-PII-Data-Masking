
import unittest

from src.privacyshield import protect_record
from src.rbac import get_permission
from src.masking import mask_value


class TestPrivacyShield(unittest.TestCase):

    def setUp(self):
        self.customer = {
            "customer_id": 1,
            "full_name": "John Smith",
            "email": "john@example.com",
            "phone": "9876543210",
            "aadhaar_number": "123456789012",
            "pan_number": "ABCDE1234F",
            "account_number": "1234567890123456",
            "balance": 50000.0
        }

    def test_admin_can_view_original_data(self):
        result = protect_record(self.customer, "Admin")
        self.assertEqual(result["email"], self.customer["email"])
        self.assertEqual(result["phone"], self.customer["phone"])

    def test_support_staff_email_is_masked(self):
        result = protect_record(self.customer, "Support Staff")
        self.assertNotEqual(result["email"], self.customer["email"])

    def test_analyst_hides_email(self):
        result = protect_record(self.customer, "Analyst")
        self.assertIsNone(result["email"])

    def test_auditor_gets_partial_email(self):
        result = protect_record(self.customer, "Auditor")
        self.assertTrue(result["email"].endswith(".com"))
        self.assertIn("*", result["email"])

    def test_unknown_role_is_rejected(self):
        with self.assertRaises(ValueError):
            get_permission("Unknown Role", "email")

    def test_original_record_is_unchanged(self):
        original = self.customer.copy()
        protect_record(self.customer, "Support Staff")
        self.assertEqual(self.customer, original)

    def test_hmac_masking(self):
        first = mask_value("123456", "hashed")
        second = mask_value("123456", "hashed")
        self.assertEqual(first, second)
        self.assertEqual(len(first), 64)


if __name__ == "__main__":
    unittest.main(verbosity=2)
