# Exercise 06 — Service-Oriented Library Management System

## Student Information

- **Full Name:** Amirhossein Ghassemzadeh
- **Student ID:** 405119241
- **Course:** Advanced Software Engineering
- **Instructor:** Majid Aboutalebi
- **Programming Language:** Python 3 (3.10 or later)

## Project Overview

A library management application designed using service-oriented architecture.
Three independently running Flask services communicate through REST-style
HTTP APIs and JSON. Each service owns a separate SQLite database.

| Service | Address | Responsibility |
| --- | --- | --- |
| Member Service | `http://127.0.0.1:5001` | Register members, read profiles and request membership withdrawal |
| Book Service | `http://127.0.0.1:5002` | Register books and maintain the catalogue |
| Loan Service | `http://127.0.0.1:5003` | Manage borrowing, returning, loan history and withdrawal rules |

The terminal client provides a single interface for all three services.
Loan Service checks member and book records through their APIs before creating
a loan. Member Service forwards withdrawal requests to Loan Service, which
rejects them if the member has outstanding loans.

Available copies are calculated from the total copies and the number of active
loans. SQLite transactions prevent concurrent borrowing or withdrawal requests
from breaking the circulation rules. Member, book and loan records persist
after restarting the application.

## Running the Program

From the submission directory:

```bash
cd LibraryManagementREST
python -m pip install -r requirements.txt
python run_all.py
```

The launcher starts the three services and opens the interactive terminal menu.
Alternatively, run each service in its own terminal using:

```bash
python -m services.member_service
python -m services.book_service
python -m services.loan_service
```

Then run the client in a fourth terminal:

```bash
python main.py
```

## Tests

```bash
python -m unittest discover -s tests -v
```

The integration tests launch their own HTTP servers and temporary databases.
They cover the complete borrowing and returning workflow, membership withdrawal
restrictions, invalid input, stock availability, concurrent requests and
persistence after restarting services.

## Learning Objective

Demonstrate the design of a service-oriented application by combining
independent services with clearly defined responsibilities, REST API
communication, persistent data and coordinated business rules.

For complete service contracts, detailed setup instructions and a manual test
scenario, see the [project documentation](LibraryManagementREST/README.md).
