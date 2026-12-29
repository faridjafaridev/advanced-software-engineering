from datetime import date

import jdatetime
import pytest
from hijridate import Gregorian

from calendar_service.calendars import (FIRST_DAY, LAST_DAY, CalendarDate, convert,
                                        from_day_number, to_day_number, weekday)
from calendar_service.errors import DateOutOfRange, InvalidDate


@pytest.mark.parametrize("persian, gregorian", [
    ((1357, 11, 22), (1979, 2, 11)),
    ((1399, 12, 30), (2021, 3, 20)),
    ((1403, 1, 1), (2024, 3, 20)),
    ((1404, 1, 1), (2025, 3, 21)),
])
def test_known_persian_dates(persian, gregorian):
    assert convert(CalendarDate("PERSIAN", *persian), "GREGORIAN")[1:] == gregorian
    assert convert(CalendarDate("GREGORIAN", *gregorian), "PERSIAN")[1:] == persian


def test_every_persian_day_matches_jdatetime():
    for n in range(FIRST_DAY, LAST_DAY + 1):
        expected = jdatetime.date.fromgregorian(date=date.fromordinal(n))
        assert from_day_number(n, "PERSIAN")[1:] == (expected.year, expected.month, expected.day)


def test_islamic_stays_close_to_umm_al_qura():
    # hijridate follows the Saudi calendar, so a small gap is normal
    first, last = date(1925, 1, 1).toordinal(), date(2076, 12, 31).toordinal()
    for n in range(first, last + 1):
        g = date.fromordinal(n)
        h = Gregorian(g.year, g.month, g.day).to_hijri()
        ours = from_day_number(n, "ISLAMIC")
        days = (ours.year - h.year) * 354.37 + (ours.month - h.month) * 29.53 + ours.day - h.day
        assert abs(days) < 3, (g, ours, h)


@pytest.mark.parametrize("calendar", ["GREGORIAN", "PERSIAN", "ISLAMIC"])
def test_round_trip_for_every_day(calendar):
    for n in range(FIRST_DAY, LAST_DAY + 1):
        assert to_day_number(from_day_number(n, calendar)) == n


def test_weekday():
    assert weekday(date(2026, 12, 29).toordinal()) == "TUESDAY"


@pytest.mark.parametrize("d", [
    ("GREGORIAN", 2025, 2, 29), ("PERSIAN", 1404, 12, 30), ("PERSIAN", 1404, 7, 31),
    ("ISLAMIC", 1446, 2, 30), ("GREGORIAN", 2025, 13, 1), ("GREGORIAN", 2025, 1, 0),
])
def test_dates_that_do_not_exist(d):
    with pytest.raises(InvalidDate):
        to_day_number(CalendarDate(*d))


@pytest.mark.parametrize("d", [
    ("GREGORIAN", 1899, 12, 31), ("GREGORIAN", 2100, 1, 1), ("GREGORIAN", 0, 1, 1),
    ("PERSIAN", 1278, 1, 1), ("PERSIAN", 5000, 1, 1), ("ISLAMIC", 1, 1, 1),
])
def test_dates_outside_the_range(d):
    with pytest.raises(DateOutOfRange):
        to_day_number(CalendarDate(*d))
