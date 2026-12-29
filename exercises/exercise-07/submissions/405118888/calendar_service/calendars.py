"""Date conversion. Every date goes through Python's day number (date.toordinal)."""
from calendar import isleap, monthrange
from datetime import date
from typing import NamedTuple

from .errors import DateOutOfRange, InvalidDate

FIRST_DAY = date(1900, 1, 1).toordinal()
LAST_DAY = date(2099, 12, 31).toordinal()

WEEKDAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]

MONTH_NAMES = {
    "GREGORIAN": ["January", "February", "March", "April", "May", "June", "July",
                  "August", "September", "October", "November", "December"],
    "PERSIAN": ["Farvardin", "Ordibehesht", "Khordad", "Tir", "Mordad", "Shahrivar",
                "Mehr", "Aban", "Azar", "Dey", "Bahman", "Esfand"],
    "ISLAMIC": ["Muharram", "Safar", "Rabi al-Awwal", "Rabi al-Thani", "Jumada al-Ula",
                "Jumada al-Akhira", "Rajab", "Shaban", "Ramadan", "Shawwal",
                "Dhu al-Qadah", "Dhu al-Hijjah"],
}

# leap years in the 33-year cycle
PERSIAN_LEAPS = (1, 5, 9, 13, 17, 22, 26, 30)
NOWRUZ_1403 = date(2024, 3, 20).toordinal()

# 1 Muharram of year 1 (16 July 622, Julian)
ISLAMIC_EPOCH = 227015


class CalendarDate(NamedTuple):
    calendar: str
    year: int
    month: int
    day: int

    def __str__(self):
        return f"{self.calendar} {self.year}-{self.month:02}-{self.day:02}"


def is_leap(calendar, year):
    if calendar == "PERSIAN":
        return year % 33 in PERSIAN_LEAPS
    if calendar == "ISLAMIC":
        return (11 * year + 14) % 30 < 11
    return isleap(year)


def month_length(calendar, year, month):
    if calendar == "GREGORIAN":
        return monthrange(year, month)[1]
    if calendar == "PERSIAN":
        if month <= 6:
            return 31
        return 30 if month < 12 or is_leap(calendar, year) else 29
    if month == 12 and is_leap(calendar, year):
        return 30
    return 30 if month % 2 else 29


def _persian_leaps_before(year):
    cycles, rest = divmod(year, 33)
    return 8 * cycles + sum(leap < rest for leap in PERSIAN_LEAPS)


def _new_year(calendar, year):
    if calendar == "GREGORIAN":
        return date(year, 1, 1).toordinal()
    if calendar == "PERSIAN":
        leaps = _persian_leaps_before(year) - _persian_leaps_before(1403)
        return NOWRUZ_1403 + 365 * (year - 1403) + leaps
    return ISLAMIC_EPOCH + 354 * (year - 1) + (11 * year + 3) // 30


def day_of_year(d):
    return sum(month_length(d.calendar, d.year, m) for m in range(1, d.month)) + d.day


def _year_of(calendar, number):
    if calendar == "GREGORIAN":
        return date.fromordinal(number).year
    # guess low, then step up to the right year
    if calendar == "PERSIAN":
        year = 1403 + (number - NOWRUZ_1403) // 366 - 1
    else:
        year = (number - ISLAMIC_EPOCH) // 355
    while _new_year(calendar, year + 1) <= number:
        year += 1
    return year


def to_day_number(d):
    first, last = _year_of(d.calendar, FIRST_DAY), _year_of(d.calendar, LAST_DAY)
    if not first <= d.year <= last:
        raise DateOutOfRange(f"{d} is outside the supported range (Gregorian 1900 to 2099)")
    if not 1 <= d.month <= 12:
        raise InvalidDate(f"{d} does not exist: month must be 1 to 12")
    length = month_length(d.calendar, d.year, d.month)
    if not 1 <= d.day <= length:
        name = MONTH_NAMES[d.calendar][d.month - 1]
        raise InvalidDate(f"{d} does not exist: {name} {d.year} has {length} days")

    number = _new_year(d.calendar, d.year) + day_of_year(d) - 1
    check_range(number)
    return number


def check_range(number):
    if not FIRST_DAY <= number <= LAST_DAY:
        raise DateOutOfRange("The date is outside the supported range (Gregorian 1900 to 2099)")


def from_day_number(number, calendar):
    check_range(number)
    year = _year_of(calendar, number)
    day = number - _new_year(calendar, year) + 1
    month = 1
    while day > month_length(calendar, year, month):
        day -= month_length(calendar, year, month)
        month += 1
    return CalendarDate(calendar, year, month, day)


def convert(d, target):
    return from_day_number(to_day_number(d), target)


def weekday(number):
    return WEEKDAYS[(number - 1) % 7]
