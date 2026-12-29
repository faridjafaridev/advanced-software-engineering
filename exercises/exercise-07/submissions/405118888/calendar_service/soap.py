"""Turns a SOAP request into a function call and the result back into XML."""
from pathlib import Path

from lxml import etree

from . import calendars, working_days
from .calendars import CalendarDate
from .errors import CalendarError
from .working_days import WorkingCalendar

SOAP = "http://schemas.xmlsoap.org/soap/envelope/"
CAL = "urn:public-calendar:v1"
XS = "http://www.w3.org/2001/XMLSchema"
WSDL_FILE = Path(__file__).parent.parent / "wsdl" / "calendar.wsdl"

# requests are checked against the schema in the WSDL
SCHEMA = etree.XMLSchema(etree.parse(WSDL_FILE).find(f".//{{{XS}}}schema"))


class BadRequest(Exception):
    pass


def _child(node, name):
    return node.find(f"{{{CAL}}}{name}")


def _text(node, name):
    return _child(node, name).text.strip()


def _date(node):
    return CalendarDate(_text(node, "calendar"), int(_text(node, "year")),
                        int(_text(node, "month")), int(_text(node, "day")))


def _working_calendar(request):
    node = _child(request, "workingCalendar")
    return WorkingCalendar(
        [day.text.strip() for day in node.findall(f"{{{CAL}}}weekendDay")],
        [_date(h) for h in node.findall(f"{{{CAL}}}holiday")],
    )


def convert_date(request):
    number = calendars.to_day_number(_date(_child(request, "date")))
    return {
        "date": calendars.from_day_number(number, _text(request, "targetCalendar")),
        "weekday": calendars.weekday(number),
    }


def get_date_details(request):
    d = _date(_child(request, "date"))
    number = calendars.to_day_number(d)
    return {
        "weekday": calendars.weekday(number),
        "monthName": calendars.MONTH_NAMES[d.calendar][d.month - 1],
        "daysInMonth": calendars.month_length(d.calendar, d.year, d.month),
        "dayOfYear": calendars.day_of_year(d),
        "leapYear": calendars.is_leap(d.calendar, d.year),
    }


def check_working_day(request):
    number = calendars.to_day_number(_date(_child(request, "date")))
    status = _working_calendar(request).status(number)
    return {"workingDay": status == "WORKING_DAY", "status": status}


def count_working_days(request):
    return {"workingDays": working_days.count_working_days(
        _date(_child(request, "startDate")),
        _date(_child(request, "endDate")),
        _working_calendar(request),
    )}


def calculate_deadline(request):
    date, weekday = working_days.deadline(
        _date(_child(request, "startDate")),
        int(_text(request, "workingDays")),
        _working_calendar(request),
    )
    return {"deadline": date, "weekday": weekday}


OPERATIONS = {
    "ConvertDate": convert_date,
    "GetDateDetails": get_date_details,
    "CheckWorkingDay": check_working_day,
    "CountWorkingDays": count_working_days,
    "CalculateDeadline": calculate_deadline,
}


def _read_request(raw):
    # no DTDs or entities
    parser = etree.XMLParser(resolve_entities=False, no_network=True,
                             remove_comments=True, remove_pis=True)
    try:
        root = etree.fromstring(raw, parser)
    except (etree.XMLSyntaxError, ValueError) as error:
        raise BadRequest(f"The request is not well-formed XML: {error}")
    if root.getroottree().docinfo.doctype:
        raise BadRequest("DTDs are not allowed")
    if root.tag != f"{{{SOAP}}}Envelope":
        raise BadRequest("Expected a SOAP 1.1 envelope")

    body = root.find(f"{{{SOAP}}}Body")
    if body is None or len(body) != 1:
        raise BadRequest("The SOAP body must contain exactly one request")
    request = body[0]
    name = etree.QName(request)
    if name.namespace != CAL or name.localname not in OPERATIONS:
        raise BadRequest(f"Unknown operation: {name.localname}")
    if not SCHEMA.validate(request):
        raise BadRequest(f"The request does not match the WSDL: {SCHEMA.error_log[0].message}")
    return name.localname, request


def _add(parent, name, value):
    node = etree.SubElement(parent, f"{{{CAL}}}{name}")
    if isinstance(value, CalendarDate):
        for field, part in value._asdict().items():
            _add(node, field, part)
    elif isinstance(value, bool):
        node.text = "true" if value else "false"
    else:
        node.text = str(value)


def _envelope():
    envelope = etree.Element(f"{{{SOAP}}}Envelope", nsmap={"soap": SOAP, "cal": CAL})
    return envelope, etree.SubElement(envelope, f"{{{SOAP}}}Body")


def _fault(code, message, detail=None):
    envelope, body = _envelope()
    fault = etree.SubElement(body, f"{{{SOAP}}}Fault")
    etree.SubElement(fault, "faultcode").text = f"soap:{code}"
    etree.SubElement(fault, "faultstring").text = message
    if detail:
        node = etree.SubElement(etree.SubElement(fault, "detail"), f"{{{CAL}}}{detail}")
        _add(node, "message", message)
    return envelope


def handle(raw):
    """Returns (HTTP status, response XML)."""
    status = 500  # SOAP 1.1 faults are always 500
    try:
        name, request = _read_request(raw)
        result = OPERATIONS[name](request)
        envelope, body = _envelope()
        response = etree.SubElement(body, f"{{{CAL}}}{name}Response")
        for field, value in result.items():
            _add(response, field, value)
        status = 200
    except BadRequest as error:
        envelope = _fault("Client", str(error))
    except CalendarError as error:
        envelope = _fault("Client", str(error), type(error).__name__)
    return status, etree.tostring(envelope, xml_declaration=True, encoding="UTF-8")
