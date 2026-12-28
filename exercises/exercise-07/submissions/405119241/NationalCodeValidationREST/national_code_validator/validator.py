"""Structural validation of an Iranian national code."""


class NationalCodeValidator:
    """Reusable validator with a single public interface."""

    @staticmethod
    def validate(code: str) -> tuple[bool, str]:
        """Return (is_valid, message) for the two structural rules."""
        if not isinstance(code, str):
            return False, "National code must be a string."

        if len(code) != 10:
            return False, "National code must contain exactly 10 characters."

        if not all("0" <= character <= "9" for character in code):
            return False, "National code must contain only digits from 0 to 9."

        return True, "National code format is valid."
