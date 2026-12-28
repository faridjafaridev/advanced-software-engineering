"""Example client application for the validation component."""

from national_code_validator import NationalCodeValidator


def main():
    code = input("Enter your national code: ")
    is_valid, message = NationalCodeValidator.validate(code)

    print(f"Valid: {is_valid}")
    print(f"Message: {message}")


if __name__ == "__main__":
    main()
