import unittest

from src.grounded_checker import check_claim


REFERENCE = (
    "Customers may return unopened items within 30 days of delivery. "
    "Refunds are issued to the original payment method after the returned item is received. "
    "Shipping fees are not refundable."
)


class GroundedCheckerTests(unittest.TestCase):
    def test_supported_example(self):
        result = check_claim(REFERENCE, "Customers may return unopened items within 30 days of delivery.")
        self.assertEqual(result.verdict, "supported")

    def test_unsupported_example(self):
        result = check_claim(REFERENCE, "The company guarantees overnight delivery and pays customers a $50 bonus for every purchase.")
        self.assertEqual(result.verdict, "unsupported")

    def test_in_between_example(self):
        result = check_claim(REFERENCE, "A refund goes back to the original payment method.")
        self.assertEqual(result.verdict, "uncertain")


if __name__ == "__main__":
    unittest.main()
