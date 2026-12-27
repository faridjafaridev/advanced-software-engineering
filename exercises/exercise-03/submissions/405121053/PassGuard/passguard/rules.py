"""Password validation rules for PassGuard."""

from abc import ABC, abstractmethod
from typing import List

COMMON_PASSWORDS = [
    "password", "password1", "password1!", "p@ssw0rd", "passw0rd!",
    "12345678", "123456789", "qwerty123", "qwerty123!", "admin123",
    "welcome1!", "iloveyou",
]


class PasswordRule(ABC):
    """Base class for password validation rules."""

    @abstractmethod
    def check(self, password: str) -> bool:
        """Return True if the rule passes for the given password."""

    @abstractmethod
    def get_description(self) -> str:
        """Return a human-readable description of the rule."""


class MinLengthRule(PasswordRule):
    """Password must be at least the given number of characters."""

    def __init__(self, min_length: int = 8) -> None:
        self.min_length = min_length

    def check(self, password: str) -> bool:
        return len(password) >= self.min_length

    def get_description(self) -> str:
        return f"At least {self.min_length} characters"


class UppercaseRule(PasswordRule):
    """Password must contain at least one uppercase letter."""

    def check(self, password: str) -> bool:
        return any(c.isupper() for c in password)

    def get_description(self) -> str:
        return "Contains an uppercase letter"


class LowercaseRule(PasswordRule):
    """Password must contain at least one lowercase letter."""

    def check(self, password: str) -> bool:
        return any(c.islower() for c in password)

    def get_description(self) -> str:
        return "Contains a lowercase letter"


class DigitRule(PasswordRule):
    """Password must contain at least one digit."""

    def check(self, password: str) -> bool:
        return any(c.isdigit() for c in password)

    def get_description(self) -> str:
        return "Contains a digit"


class SymbolRule(PasswordRule):
    """Password must contain at least one non-alphanumeric symbol."""

    def check(self, password: str) -> bool:
        return any(not c.isalnum() for c in password)

    def get_description(self) -> str:
        return "Contains a symbol"


class CommonPasswordRule(PasswordRule):
    """Password must not be in a list of commonly used passwords."""

    def __init__(self, common_passwords: List[str] | None = None) -> None:
        words = COMMON_PASSWORDS if common_passwords is None else common_passwords
        self.common_passwords = {word.lower() for word in words}

    def check(self, password: str) -> bool:
        return password.lower() not in self.common_passwords

    def get_description(self) -> str:
        return "Not a common password"


class RuleProvider(ABC):
    """Base class for password rule providers."""

    @abstractmethod
    def get_rules(self) -> List[PasswordRule]:
        """Return the list of rules to apply."""


class DefaultRuleProvider(RuleProvider):
    """Default set of password validation rules."""

    def __init__(self, common_passwords: List[str] | None = None) -> None:
        self.common_passwords = common_passwords

    def get_rules(self) -> List[PasswordRule]:
        return [
            MinLengthRule(8),
            UppercaseRule(),
            LowercaseRule(),
            DigitRule(),
            SymbolRule(),
            CommonPasswordRule(self.common_passwords),
        ]
