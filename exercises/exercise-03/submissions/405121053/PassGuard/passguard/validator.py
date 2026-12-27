"""Password validation for PassGuard."""

from dataclasses import dataclass
from enum import Enum
from typing import List

from .rules import PasswordRule, DefaultRuleProvider, RuleProvider


class StrengthLevel(Enum):
    """Password strength level."""

    WEAK = "weak"
    MEDIUM = "medium"
    STRONG = "strong"


@dataclass
class ValidationResult:
    """Result of validating a password."""

    score: int
    level: StrengthLevel
    problems: List[str]
    passed_rules: List[str]


def calculate_score(password: str, rules: List[PasswordRule]) -> int:
    """Calculate a password strength score from 0 to 100.

    Below length 4 the score is 0. Below length 8 it is at most 39 (weak).
    If any rule fails it is at most 69 (never strong).
    """
    if len(password) < 4:
        return 0

    score = 0

    # Length contributes up to 50 points
    if len(password) >= 8:
        score += 25
    if len(password) >= 12:
        score += 15
    if len(password) >= 16:
        score += 10

    # Character variety contributes up to 50 points
    has_lower = any(c.islower() for c in password)
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_symbol = any(not c.isalnum() for c in password)

    if has_lower:
        score += 10
    if has_upper:
        score += 10
    if has_digit:
        score += 15
    if has_symbol:
        score += 15

    if len(password) < 8:
        return min(score, 39)
    if not all(rule.check(password) for rule in rules):
        return min(score, 69)

    return score


def determine_level(score: int) -> StrengthLevel:
    """Determine the strength level from a score (0-100)."""
    if score < 40:
        return StrengthLevel.WEAK
    elif score < 70:
        return StrengthLevel.MEDIUM
    else:
        return StrengthLevel.STRONG


def validate(password: str, provider: RuleProvider = None) -> ValidationResult:
    """Validate a password against a set of rules.

    Parameters:
        password: The password string to validate.
        provider: Optional rule provider (defaults to DefaultRuleProvider).

    Returns:
        A ValidationResult with score (0-100), strength level,
        failed rule descriptions, and passed rule descriptions.
    """
    if provider is None:
        provider = DefaultRuleProvider()

    rules = provider.get_rules()

    problems = []
    passed_rules = []

    for rule in rules:
        if rule.check(password):
            passed_rules.append(rule.get_description())
        else:
            problems.append(rule.get_description())

    score = calculate_score(password, rules)
    level = determine_level(score)

    return ValidationResult(
        score=score,
        level=level,
        problems=problems,
        passed_rules=passed_rules,
    )
