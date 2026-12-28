"""Temperature conversion logic and public COM interface."""

import math


class TemperatureConverter:
    # Metadata used by pywin32 when registering the COM component.
    _reg_clsid_ = "{81BB0834-382B-4EDF-A214-FD42C5B0C694}"
    _reg_progid_ = "ASE.TemperatureConverter"
    _reg_desc_ = "Temperature Converter COM Component"
    _public_methods_ = ["CelsiusToFahrenheit", "FahrenheitToCelsius"]

    def CelsiusToFahrenheit(self, celsius):
        celsius = float(celsius)
        if not math.isfinite(celsius):
            raise ValueError("Temperature must be a finite number.")
        return celsius * 1.8 + 32

    def FahrenheitToCelsius(self, fahrenheit):
        fahrenheit = float(fahrenheit)
        if not math.isfinite(fahrenheit):
            raise ValueError("Temperature must be a finite number.")
        return (fahrenheit - 32) / 1.8
