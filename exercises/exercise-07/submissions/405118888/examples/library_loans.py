"""A university library using the calendar service to work out when books are due.

It only knows the WSDL address, nothing about how the service is written.
"""
import sys

from zeep import Client
from zeep.exceptions import Fault

WSDL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8019/calendar?wsdl"
calendar = Client(WSDL).service

# closed on Fridays and for the first four days of Nowruz
OPENING_DAYS = {
    "weekendDay": ["FRIDAY"],
    "holiday": [{"calendar": "PERSIAN", "year": 1406, "month": 1, "day": d}
                for d in (1, 2, 3, 4)],
}


def show(d):
    return f"{d['year']}-{d['month']:02}-{d['day']:02}"


def lend(title, borrowed, days):
    due = calendar.CalculateDeadline(
        startDate=borrowed, workingDays=days, workingCalendar=OPENING_DAYS)
    persian = calendar.ConvertDate(date=due.deadline, targetCalendar="PERSIAN").date
    print(f"{title}: due {due.weekday.title()} {show(due.deadline)} (Persian {show(persian)})")


lend("Software Engineering", {"calendar": "GREGORIAN", "year": 2027, "month": 3, "day": 15}, 10)

# a typing mistake at the desk
try:
    lend("Clean Code", {"calendar": "GREGORIAN", "year": 2027, "month": 2, "day": 30}, 10)
except Fault as fault:
    print(f"Clean Code: refused. {fault.message}")
