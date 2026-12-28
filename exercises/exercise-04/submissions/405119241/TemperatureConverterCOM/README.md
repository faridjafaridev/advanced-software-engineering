# Temperature Converter COM Component

## Project Overview

A Python temperature-conversion component implemented using Microsoft's
Component Object Model (COM). The component exposes two public methods
through COM Automation. The client application uses the registered ProgID
to activate the component, without directly importing its implementation.

The component is registered as an in-process COM server on Windows. No
network, HTTP API, Web Service, or database is required.

## Public Interface

| Method | Input | Return value |
| --- | --- | --- |
| `CelsiusToFahrenheit(celsius)` | Degrees Celsius | Degrees Fahrenheit |
| `FahrenheitToCelsius(fahrenheit)` | Degrees Fahrenheit | Degrees Celsius |

- ProgID: `ASE.TemperatureConverter`
- CLSID: `{81BB0834-382B-4EDF-A214-FD42C5B0C694}`

The converter accepts finite numeric temperatures, including negative
values and decimals. It performs scale conversion, not physical-range
validation.

## Architecture

```text
main.py (Client)
       |
       | COM Automation / IDispatch
       v
TemperatureConverter (COM Component)
       |
       +-- CelsiusToFahrenheit()
       +-- FahrenheitToCelsius()
```

## Requirements

- Windows 10 or 11 for COM registration and activation.
- Python 3 (Python 3.12 recommended).
- pywin32.

## Setup and Execution

Extract the project to a permanent folder and open a terminal in the
TemperatureConverterCOM directory.

1. Install the dependency using the Python interpreter you will use to
   register and run the component:

   ```bash
   python -m pip install -r requirements.txt
   ```

2. Open a terminal as Administrator, navigate to this same project folder,
   and register the component:

   ```bash
   python register_component.py
   ```

   The registration should display the ProgID
   `ASE.TemperatureConverter`. Use the same Python installation and
   architecture (32-bit or 64-bit) for registration and the client.

3. In a normal terminal in the project directory, run the client:

   ```bash
   python main.py
   ```

   Choose a conversion and enter a numeric value. Example: 25 C = 77.00 F.

   Do not move or delete the project directory while it is registered.
   If moved, unregister the old location and register the new one.

## Tests

The arithmetic can be tested independently on any operating system,
without pywin32 or COM registration:

```bash
python -m unittest discover -s tests -p test_converter.py -v
```

After successful registration on Windows, run all unit and COM integration
tests:

```bash
python -m unittest discover -s tests -v
```

The two integration tests use COM activation and do not import the
component implementation. These tests are skipped on non-Windows systems.

## Unregister the Component

After finishing, run the following command as Administrator from the
project directory:

```bash
python register_component.py --unregister
```

This removes this component's registration from the Windows Registry.
The project files are not deleted.

## Project Structure

```text
TemperatureConverterCOM/
├── component/
│   ├── __init__.py
│   └── temperature_converter.py
├── tests/
│   ├── test_converter.py
│   └── test_com_integration.py
├── main.py
├── register_component.py
├── requirements.txt
└── README.md
```
