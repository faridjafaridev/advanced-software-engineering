"""Tests the actual registered COM interface on Windows."""

import sys
import unittest


@unittest.skipUnless(sys.platform == "win32", "Windows COM is required")
class TestCOMIntegration(unittest.TestCase):
    def setUp(self):
        import pythoncom
        from win32com.client import Dispatch

        self.converter = Dispatch(
            "ASE.TemperatureConverter",
            clsctx=pythoncom.CLSCTX_INPROC_SERVER,
        )

    def test_celsius_to_fahrenheit_via_com(self):
        self.assertAlmostEqual(self.converter.CelsiusToFahrenheit(25), 77)

    def test_fahrenheit_to_celsius_via_com(self):
        self.assertAlmostEqual(self.converter.FahrenheitToCelsius(32), 0)


if __name__ == "__main__":
    unittest.main()
