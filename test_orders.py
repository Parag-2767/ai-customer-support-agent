
import unittest
from src.orders import add_order, get_order


class TestOrderManagement(unittest.TestCase):

    def test_existing_order_with_correct_email(self):
        add_order(
            "TEST1001",
            "Test Customer",
            "Laptop",
            "Shipped",
            "2026-12-20",
            "test@example.com"
        )

        order = get_order("TEST1001", "test@example.com")

        self.assertIsNotNone(order)
        self.assertEqual(order["status"], "Shipped")

    def test_wrong_email_denied(self):
        order = get_order("TEST1001", "wrong@example.com")
        self.assertIsNone(order)

    def test_missing_order(self):
        order = get_order("UNKNOWN999", "test@example.com")
        self.assertIsNone(order)


if __name__ == "__main__":
    unittest.main()
