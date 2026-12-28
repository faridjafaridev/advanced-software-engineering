# National Code Validator

A reusable Python software component for validating the **format** of an Iranian national code.

## Goal

Demonstrate component-based software engineering through an independent
validation package with a public interface and a separate client program.

## Validation rules

1. The input must be a string of exactly ten characters.
2. Every character must be an ASCII digit between 0 and 9.

The component returns a tuple: `(is_valid: bool, message: str)`.
Leading zeros are preserved. Persian/Arabic digits, spaces, and other
characters are rejected under the specified ASCII-only rule.
The component does not check the national-code checksum, registration,
or actual identity. A valid format does not establish a valid identity.

## Project structure

```text
NationalCodeValidator/
├── national_code_validator/
│   ├── __init__.py
│   └── validator.py
├── tests/
│   └── test_validator.py
├── main.py
├── pyproject.toml
└── README.md
```

## Run

Python 3.9 or later; no third-party runtime dependencies.

From the project directory:

```bash
python main.py
```

## Reuse in another project

Optionally install the package with:

```bash
python -m pip install .
```

Then use the public interface:

```python
from national_code_validator import NationalCodeValidator

valid, message = NationalCodeValidator.validate("0123456789")
print(valid, message)
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Architecture

The main program handles input/output. The component performs validation
independently, without access to the console, network, or a database.
Other applications can reuse the same public interface without copying
the implementation.
