class CalendarError(Exception):
    """Each subclass has the same name as its fault in the WSDL."""


class InvalidDate(CalendarError):
    pass


class DateOutOfRange(CalendarError):
    pass


class InvalidPeriod(CalendarError):
    pass


class InvalidWorkingCalendar(CalendarError):
    pass
