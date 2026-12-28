"""Client program: calls the converter through COM, not a direct import."""

import math
import sys


def main():
    if sys.platform != "win32":
        print("This COM client requires Windows.")
        return 1

    try:
        import pythoncom
        import pywintypes
        from win32com.client import Dispatch
    except ImportError:
        print("Install pywin32: python -m pip install -r requirements.txt")
        return 1

    try:
        converter = Dispatch(
            "ASE.TemperatureConverter",
            clsctx=pythoncom.CLSCTX_INPROC_SERVER,
        )
    except pywintypes.com_error as error:
        print("Could not activate the COM component.")
        print("Run python register_component.py in an administrator terminal.")
        print(error)
        return 1

    print("Temperature Converter (COM)")
    print("1. Celsius to Fahrenheit")
    print("2. Fahrenheit to Celsius")

    choice = input("Choose an option (1 or 2): ").strip()
    if choice not in ("1", "2"):
        print("Invalid option.")
        return 1

    try:
        temperature = float(input("Enter the temperature: "))
        if not math.isfinite(temperature):
            raise ValueError
    except ValueError:
        print("Enter a finite numeric temperature.")
        return 1

    try:
        # All conversion calculations are done in the COM component.
        if choice == "1":
            result = converter.CelsiusToFahrenheit(temperature)
            print(f"{temperature:g} C = {result:.2f} F")
        else:
            result = converter.FahrenheitToCelsius(temperature)
            print(f"{temperature:g} F = {result:.2f} C")
    except pywintypes.com_error as error:
        print(f"COM method call failed: {error}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
