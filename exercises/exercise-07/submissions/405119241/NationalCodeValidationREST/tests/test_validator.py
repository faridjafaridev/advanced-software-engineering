import unittest

from national_code_validator import NationalCodeValidator


class TestNationalCodeValidator(unittest.TestCase):
    def test_ten_ascii_digits(self):
        self.assertTrue(NationalCodeValidator.validate("1234567890")[0])

    def test_leading_zero(self):
        self.assertTrue(NationalCodeValidator.validate("0123456789")[0])

    def test_short_code(self):
        valid, message = NationalCodeValidator.validate("123456789")
        self.assertFalse(valid)
        self.assertIn("10 characters", message)

    def test_long_code(self):
        self.assertFalse(NationalCodeValidator.validate("12345678901")[0])

    def test_letters(self):
        valid, message = NationalCodeValidator.validate("123456789A")
        self.assertFalse(valid)
        self.assertIn("digits", message)

    def test_punctuation(self):
        self.assertFalse(NationalCodeValidator.validate("123456789-")[0])

    def test_whitespace(self):
        self.assertFalse(NationalCodeValidator.validate("123456789 ")[0])

    def test_non_ascii_digits(self):
        self.assertFalse(NationalCodeValidator.validate("۱۲۳۴۵۶۷۸۹۰")[0])

    def test_empty_input(self):
        self.assertFalse(NationalCodeValidator.validate("")[0])

    def test_integer_input(self):
        self.assertFalse(NationalCodeValidator.validate(1234567890)[0])


if __name__ == "__main__":
    unittest.main()
