"""Unit tests for the conversion logic; no COM registration is needed."""

import unittest

from component.temperature_converter import TemperatureConverter


class TestTemperatureConverter(unittest.TestCase):
    def setUp(self):
        self.converter = TemperatureConverter()

    def test_freezing_point_celsius(self):
        self.assertAlmostEqual(self.converter.CelsiusToFahrenheit(0), 32)

    def test_boiling_point_celsius(self):
        self.assertAlmostEqual(self.converter.CelsiusToFahrenheit(100), 212)

    def test_freezing_point_fahrenheit(self):
        self.assertAlmostEqual(self.converter.FahrenheitToCelsius(32), 0)

    def test_boiling_point_fahrenheit(self):
        self.assertAlmostEqual(self.converter.FahrenheitToCelsius(212), 100)

    def test_negative_temperature(self):
        self.assertAlmostEqual(self.converter.CelsiusToFahrenheit(-40), -40)
        self.assertAlmostEqual(self.converter.FahrenheitToCelsius(-40), -40)

    def test_decimal_temperature(self):
        self.assertAlmostEqual(self.converter.CelsiusToFahrenheit(36.5), 97.7)

    def test_round_trip(self):
        fahrenheit = self.converter.CelsiusToFahrenheit(25)
        self.assertAlmostEqual(self.converter.FahrenheitToCelsius(fahrenheit), 25)

    def test_invalid_temperature(self):
        with self.assertRaises(ValueError):
            self.converter.CelsiusToFahrenheit("abc")

    def test_non_finite_temperature(self):
        with self.assertRaises(ValueError):
            self.converter.FahrenheitToCelsius(float("inf"))


if __name__ == "__main__":
    unittest.main()
