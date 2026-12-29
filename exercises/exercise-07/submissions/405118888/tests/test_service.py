"""Black-box tests: these only use the published WSDL and the HTTP address."""
import subprocess
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest
from lxml import etree
from zeep import Client
from zeep.exceptions import Fault

from calendar_service.server import create_server

ROOT = Path(__file__).parent.parent
CAL = "{urn:public-calendar:v1}"
WSDL1 = "{http://schemas.xmlsoap.org/wsdl/}"
WSDL2 = "{http://www.w3.org/ns/wsdl}"
XS = "{http://www.w3.org/2001/XMLSchema}"

WEEKEND = {"weekendDay": ["SATURDAY", "SUNDAY"]}


def greg(year, month, day):
    return {"calendar": "GREGORIAN", "year": year, "month": month, "day": day}


def persian(year, month, day):
    return {"calendar": "PERSIAN", "year": year, "month": month, "day": day}


@pytest.fixture(scope="module")
def url():
    server = create_server(port=0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server.public_url
    server.shutdown()


@pytest.fixture(scope="module")
def service(url):
    return Client(url + "/calendar?wsdl").service


def fault_name(call, **kwargs):
    with pytest.raises(Fault) as info:
        call(**kwargs)
    return etree.QName(info.value.detail[0]).localname


def post(url, data):
    request = urllib.request.Request(url + "/calendar", data, {"Content-Type": "text/xml"})
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()


def test_convert_date(service):
    result = service.ConvertDate(date=greg(2025, 3, 21), targetCalendar="PERSIAN")
    assert (result.date.year, result.date.month, result.date.day) == (1404, 1, 1)
    assert result.weekday == "FRIDAY"


def test_get_date_details(service):
    result = service.GetDateDetails(date=persian(1403, 12, 30))
    assert result.monthName == "Esfand"
    assert result.daysInMonth == 30
    assert result.dayOfYear == 366
    assert result.leapYear is True


@pytest.mark.parametrize("day, status", [
    (1, "HOLIDAY"), (2, "WORKING_DAY"), (3, "WEEKEND"),
])
def test_check_working_day(service, day, status):
    result = service.CheckWorkingDay(
        date=greg(2026, 1, day), workingCalendar={**WEEKEND, "holiday": [greg(2026, 1, 1)]})
    assert result.status == status
    assert result.workingDay is (status == "WORKING_DAY")


def test_count_working_days(service):
    def count(start, end, calendar):
        return service.CountWorkingDays(startDate=start, endDate=end, workingCalendar=calendar)

    assert count(greg(2026, 1, 1), greg(2026, 1, 31), WEEKEND) == 22
    assert count(greg(2026, 1, 5), greg(2026, 1, 5), WEEKEND) == 1
    assert count(greg(2026, 1, 3), greg(2026, 1, 4), WEEKEND) == 0
    assert count(greg(2026, 1, 1), greg(2026, 1, 31), {}) == 31


def test_deadline_with_holidays_in_another_calendar(service):
    # 20 March 2025 is a Thursday, and Nowruz is the Friday after it
    result = service.CalculateDeadline(
        startDate=greg(2025, 3, 20), workingDays=1,
        workingCalendar={**WEEKEND, "holiday": [persian(1404, 1, 1)]})
    assert (result.deadline.month, result.deadline.day) == (3, 24)
    assert result.weekday == "MONDAY"


def test_every_declared_fault(service):
    nonstop = {"weekendDay": ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY",
                              "FRIDAY", "SATURDAY", "SUNDAY"]}
    bad, far, ok = greg(2025, 2, 29), greg(2150, 1, 1), greg(2025, 1, 1)
    calls = {
        "ConvertDate": lambda d, w: dict(date=d, targetCalendar="ISLAMIC"),
        "GetDateDetails": lambda d, w: dict(date=d),
        "CheckWorkingDay": lambda d, w: dict(date=d, workingCalendar=w),
        "CountWorkingDays": lambda d, w: dict(startDate=d, endDate=ok, workingCalendar=w),
        "CalculateDeadline": lambda d, w: dict(startDate=d, workingDays=3, workingCalendar=w),
    }
    for name, args in calls.items():
        assert fault_name(service[name], **args(bad, WEEKEND)) == "InvalidDate"
        assert fault_name(service[name], **args(far, WEEKEND)) == "DateOutOfRange"
        if name not in ("ConvertDate", "GetDateDetails"):
            assert fault_name(service[name], **args(ok, nonstop)) == "InvalidWorkingCalendar"

    assert fault_name(service.CountWorkingDays, startDate=greg(2025, 1, 2), endDate=ok,
                      workingCalendar=WEEKEND) == "InvalidPeriod"
    assert fault_name(service.CalculateDeadline, startDate=greg(2099, 12, 31), workingDays=1,
                      workingCalendar=WEEKEND) == "DateOutOfRange"


@pytest.mark.parametrize("body, message", [
    (b"hello", b"not well-formed"),
    (b"<a/>", b"SOAP 1.1 envelope"),
    (b'<!DOCTYPE a [<!ENTITY x "y">]><a>&x;</a>', b"DTDs are not allowed"),
    (b'<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/"><s:Body>'
     b'<Nope xmlns="urn:public-calendar:v1"/></s:Body></s:Envelope>', b"Unknown operation"),
    (b'<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/"><s:Body>'
     b'<ConvertDate xmlns="urn:public-calendar:v1"/></s:Body></s:Envelope>',
     b"does not match the WSDL"),
])
def test_bad_requests_get_a_soap_fault(url, body, message):
    status, answer = post(url, body)
    assert status == 500
    assert message in answer


def test_responses_match_the_schema(url):
    schema = etree.XMLSchema(etree.parse(ROOT / "wsdl/calendar.wsdl").find(f".//{XS}schema"))
    request = (
        '<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/"><s:Body>'
        '<ConvertDate xmlns="urn:public-calendar:v1"><date><calendar>GREGORIAN</calendar>'
        '<year>2025</year><month>{}</month><day>21</day></date>'
        '<targetCalendar>PERSIAN</targetCalendar></ConvertDate></s:Body></s:Envelope>')
    status, answer = post(url, request.format(3).encode())
    assert status == 200
    schema.assertValid(etree.fromstring(answer).find(f".//{CAL}ConvertDateResponse"))
    status, answer = post(url, request.format(13).encode())
    assert status == 500
    schema.assertValid(etree.fromstring(answer).find(f".//{CAL}InvalidDate"))


def test_both_wsdl_versions_describe_the_same_service():
    old = etree.parse(ROOT / "wsdl/calendar.wsdl")
    new = etree.parse(ROOT / "wsdl/calendar-2.0.wsdl")

    def schema(tree):
        text = etree.tostring(tree.find(f".//{XS}schema"), with_tail=False, encoding="unicode")
        return etree.canonicalize(text, strip_text=True, rewrite_prefixes=True)

    def faults(operation, tag, attribute):
        return {f.get(attribute).split(":")[-1].removesuffix("Fault")
                for f in operation.findall(tag)}

    assert schema(old) == schema(new)
    assert (
        {o.get("name"): faults(o, WSDL1 + "fault", "name")
         for o in old.findall(f"{WSDL1}portType/{WSDL1}operation")}
        == {o.get("name"): faults(o, WSDL2 + "outfault", "ref")
            for o in new.findall(f"{WSDL2}interface/{WSDL2}operation")})


def test_public_pages(url):
    for path in ("/", "/calendar?wsdl", "/calendar?wsdl20", "/changes.atom"):
        with urllib.request.urlopen(url + path) as response:
            body = response.read()
            assert response.status == 200
            assert b"SERVICE_ADDRESS" not in body


def test_library_example(url):
    run = subprocess.run([sys.executable, ROOT / "examples/library_loans.py",
                          url + "/calendar?wsdl"], capture_output=True, text=True, check=True)
    assert "Software Engineering: due Wednesday 2027-03-31 (Persian 1406-01-11)" in run.stdout
    assert "Clean Code: refused" in run.stdout
