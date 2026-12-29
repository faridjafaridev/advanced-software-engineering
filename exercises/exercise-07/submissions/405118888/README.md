# Public Calendar Service

- نام و نام خانوادگی: یلدا شعبانی
- شماره‌ی دانشجویی: 405118888
- زبان برنامه‌نویسی و نسخه: Python 3.13
- روش اجرای برنامه: در بخش Run it آمده است

A SOAP web service that converts dates between the Gregorian, Persian and Islamic
calendars, counts working days and calculates deadlines.

**Full documentation: [documentation.pdf](documentation.pdf)**

The documentation follows chapter 19 of Sommerville, *Software Engineering*, 9th edition.

## Run it

```
pip install -r requirements.txt
python -m calendar_service.server
```

The service description (WSDL) is then at http://localhost:8019/calendar?wsdl

## Try it

Keep the service running and open a second terminal:

```
pip install -r requirements-dev.txt
python examples/library_loans.py
```

This plays the part of another organization, a library that works out when books are due.

## Operations

| Operation | What it does |
|---|---|
| ConvertDate | converts a date to another calendar |
| GetDateDetails | gives the weekday, month name, leap year and more |
| CheckWorkingDay | says if a date is a working day, weekend or holiday |
| CountWorkingDays | counts the working days between two dates |
| CalculateDeadline | finds the date after a number of working days |

## Tests

```
python -m pytest
```
