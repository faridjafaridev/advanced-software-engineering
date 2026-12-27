import unittest

from passguard import StrengthLevel, validate


class ValidateTest(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(validate("").score, 0)

    def test_short_is_weak(self):
        self.assertEqual(validate("Ab1!").level, StrengthLevel.WEAK)

    def test_failed_rule_is_never_strong(self):
        self.assertNotEqual(validate("a" * 16).level, StrengthLevel.STRONG)

    def test_common_password(self):
        result = validate("Password1!")
        self.assertIn("Not a common password", result.problems)
        self.assertNotEqual(result.level, StrengthLevel.STRONG)

    def test_strong(self):
        result = validate("Blue-Tiger-42x")
        self.assertEqual(result.level, StrengthLevel.STRONG)
        self.assertEqual(result.problems, [])


if __name__ == "__main__":
    unittest.main()
