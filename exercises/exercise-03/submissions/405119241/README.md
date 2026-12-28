# Exercise 03 — Software Component Development

## Student Information

- **Full Name:** Amirhossein Ghassemzadeh
- **Student ID:** 405119241
- **Course:** Advanced Software Engineering
- **Instructor:** Majid Aboutalebi
- **Programming Language:** Python 3.9 or later

## Project: National Code Validator

This project implements a reusable software component for validating the format of an Iranian national code. It demonstrates component-based software engineering through an independent Python package and a separate client application.

## Component Interface

`NationalCodeValidator.validate(code: str) -> tuple[bool, str]`

- **Input:** A national code as a string, preserving leading zeros.
- **Output:** A Boolean indicating whether the format is valid and a descriptive message.

The component checks that the input contains exactly 10 characters and that every character is an ASCII digit from 0 to 9. Invalid input is rejected with a reason. The component checks format only; it does not verify a national-code checksum or a person's identity.

## Running the Program

No external runtime libraries are required. Open a terminal in this submission directory and run:

```bash
cd NationalCodeValidator
python main.py
```

Enter a sample code when prompted. The program displays the validation result and its explanation.

## Running the Tests

From the same project directory, run:

```bash
python -m unittest discover -s tests -v
```

## Learning Objective

Demonstrate encapsulation, separation of responsibilities, a defined public interface, and reusability. The validation component can be imported and used by other applications without depending on the console program.

For installation and usage examples, see the [project documentation](NationalCodeValidator/README.md).
