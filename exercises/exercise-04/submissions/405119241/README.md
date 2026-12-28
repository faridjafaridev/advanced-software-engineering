# Exercise 04 — Standard Software Component (COM)

## Student Information

- **Full Name:** Amirhossein Ghassemzadeh
- **Student ID:** 405119241
- **Course:** Advanced Software Engineering
- **Instructor:** Majid Aboutalebi
- **Programming Language:** Python 3 (Python 3.12 recommended)
- **Component Standard:** Microsoft Component Object Model (COM)

## Project: Temperature Converter COM Component

This project implements a reusable software component using the COM
standard and Python's pywin32 library. The component converts temperatures
between Celsius and Fahrenheit. A separate client activates the registered
component through COM Automation rather than importing its implementation
directly.

## Public Interface

The component is registered with the ProgID `ASE.TemperatureConverter`
and exposes two public methods:

| Method | Input | Output |
| --- | --- | --- |
| `CelsiusToFahrenheit(celsius)` | Degrees Celsius | Degrees Fahrenheit |
| `FahrenheitToCelsius(fahrenheit)` | Degrees Fahrenheit | Degrees Celsius |

Finite numeric temperatures, including negative values and decimals, are
supported. The component performs scale conversion, not physical-range
validation.

## Running the Program

The COM component requires Windows and pywin32. From this submission
directory, run:

```bash
cd TemperatureConverterCOM
python -m pip install -r requirements.txt
```

Open an Administrator terminal in the project directory and register the component:

```bash
python register_component.py
```

Then run the separate client in a normal terminal using the same Python installation:

```bash
python main.py
```

Select a conversion and enter a temperature when prompted.

## Testing

The nine unit tests verify the conversion logic independently.
Two integration tests verify the actual COM interface after registration on
Windows. Run all tests from the project directory:

```bash
python -m unittest discover -s tests -v
```

## Unregistering the Component

After testing, remove the registration using an Administrator terminal:

```bash
python register_component.py --unregister
```

## Learning Objective

Demonstrate the implementation, registration, activation, and use of
a standardized software component. COM provides a defined interface that
allows client applications to use the component without depending on its
internal implementation.

For further details, see the [project documentation](TemperatureConverterCOM/README.md).
