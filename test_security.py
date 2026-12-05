
import unittest

from src.auth import authenticate_user, create_user
from src.rbac import get_permission
from src.privacyshield import protect_record


class TestPrivacyShieldSecurity(unittest.TestCase):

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

    def test_unknown_role_rejected(self):
        with self.assertRaises(ValueError):
            get_permission("Unknown", "email")

    def test_support_staff_cannot_view_balance(self):
        result = protect_record(self.customer, "Support Staff")
        self.assertIsNone(result["balance"])

    def test_analyst_cannot_view_email(self):
        result = protect_record(self.customer, "Analyst")
        self.assertIsNone(result["email"])

    def test_auditor_gets_masked_email(self):
        result = protect_record(self.customer, "Auditor")
        self.assertNotEqual(result["email"], self.customer["email"])
        self.assertIn("*", result["email"])

    def test_admin_can_view_original_email(self):
        result = protect_record(self.customer, "Admin")
        self.assertEqual(result["email"], self.customer["email"])

    def test_original_data_is_unchanged(self):
        original = self.customer.copy()
        protect_record(self.customer, "Support Staff")
        self.assertEqual(self.customer, original)

    def test_invalid_login_is_rejected(self):
        result = authenticate_user(
            "nonexistent_security_test_user",
            "WrongPassword123!"
        )
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
