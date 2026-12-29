import unittest

from trip_cost import FixedPrices, TripCostCalculator


class TripCostTests(unittest.TestCase):
    def setUp(self):
        self.calculator = TripCostCalculator(FixedPrices(fuel_litre=3000, hotel_night=1_000_000))

    def test_fuel(self):
        self.assertEqual(self.calculator.fuel_cost(500, litres_per_100km=8), 120_000)

    def test_hotel(self):
        self.assertEqual(self.calculator.hotel_cost(2, rooms=3), 6_000_000)

    def test_total(self):
        self.assertEqual(self.calculator.total(km=500, nights=2), 2_120_000)

    def test_per_person(self):
        self.assertEqual(self.calculator.per_person(2_120_000, 4), 530_000)

    def test_wrong_values(self):
        with self.assertRaises(ValueError):
            self.calculator.fuel_cost(-1)
        with self.assertRaises(ValueError):
            self.calculator.per_person(1000, 0)

    def test_any_price_source_works(self):
        class FreeHotels:
            def price(self, item):
                return 0 if item == "hotel_night" else 3000

        self.assertEqual(TripCostCalculator(FreeHotels()).total(km=500, nights=9), 120_000)


if __name__ == "__main__":
    unittest.main()
