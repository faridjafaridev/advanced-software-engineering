import unittest
from order_pricing import calculate_total


class TestOrderPricing(unittest.TestCase):

    def test_calculate_total(self):
        result = calculate_total(1000, 20, 10)
        self.assertEqual(result, 880)

    def test_negative_price(self):
        with self.assertRaises(ValueError):
            calculate_total(-100, 20, 10)

    def test_invalid_discount(self):
        with self.assertRaises(ValueError):
            calculate_total(1000, 120, 10)

    def test_full_discount(self):
        result = calculate_total(1000, 100, 10)
        self.assertEqual(result, 0)

    def test_invalid_tax(self):
        with self.assertRaises(ValueError):
            calculate_total(1000, 20, 150)


if __name__ == "__main__":
    unittest.main()