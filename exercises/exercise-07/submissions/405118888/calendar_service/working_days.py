from .calendars import LAST_DAY, from_day_number, to_day_number, weekday
from .errors import DateOutOfRange, InvalidPeriod, InvalidWorkingCalendar


class WorkingCalendar:
    """The caller's weekend and holidays. Holidays can be in any calendar."""

    def __init__(self, weekend=(), holidays=()):
        self.weekend = set(weekend)
        if len(self.weekend) == 7:
            raise InvalidWorkingCalendar("At least one day of the week must be a working day")
        self.holidays = {to_day_number(h) for h in holidays}

    def status(self, number):
        # a holiday that falls on a weekend is reported as weekend
        if weekday(number) in self.weekend:
            return "WEEKEND"
        if number in self.holidays:
            return "HOLIDAY"
        return "WORKING_DAY"

    def is_working(self, number):
        return self.status(number) == "WORKING_DAY"


def count_working_days(start, end, working_calendar):
    """Both ends are included."""
    first, last = to_day_number(start), to_day_number(end)
    if first > last:
        raise InvalidPeriod(f"The start date {start} is after the end date {end}")
    return sum(working_calendar.is_working(n) for n in range(first, last + 1))


def deadline(start, days, working_calendar):
    """The start date itself is not counted. Answers in the start date's calendar."""
    number = to_day_number(start)
    while days:
        number += 1
        if number > LAST_DAY:
            raise DateOutOfRange("The deadline falls after the end of 2099")
        if working_calendar.is_working(number):
            days -= 1
    return from_day_number(number, start.calendar), weekday(number)
