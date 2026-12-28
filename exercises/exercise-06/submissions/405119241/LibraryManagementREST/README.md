# REST Library Management System

**Student:** Amirhossein Ghassemzadeh  
**Student ID:** 405119241  
**Course:** Advanced Software Engineering  
**Instructor:** Majid Aboutalebi  
**Exercise 6:** Design a medium-sized service-oriented application.

A terminal-based library management application built with three independently
running Python REST web services. The services use HTTP and JSON to communicate
and each owns a separate SQLite database.

## Architecture

| Service | Address | Responsibility | Database |
| --- | --- | --- | --- |
| Member Service | http://127.0.0.1:5001 | Register members, read profiles, request membership withdrawal | members.db |
| Book Service | http://127.0.0.1:5002 | Add books and read the catalogue | books.db |
| Loan Service | http://127.0.0.1:5003 | Borrow and return books, keep loan history, enforce withdrawals | loans.db |

```text
                   Main Application (main.py)
                     /        |         \\
                    /         |          \\
                REST        REST         REST
                  /           |            \\
          Member Service  Book Service  Loan Service
            members.db      books.db      loans.db
                 ^             ^           |
                 |             |           |
                 +----- GET ---+-----------+
                 |                         ^
                 +-- PUT withdrawal -------+
```

All service interactions use HTTP requests. Each service accesses only its
own database. The client joins service responses to display membership status
and book availability.

## Run

Requires Python 3.10+ and the Flask and Requests packages. SQLite is included
with Python. Run the following in a terminal in the project directory:

```bash
python -m pip install -r requirements.txt
python run_all.py
```

The optional launcher starts all three services, opens the terminal menu,
and stops the services on exit. Server logs are saved in `data/`.

Alternatively, use four separate terminals:

```bash
# Terminal 1
python -m services.member_service

# Terminal 2
python -m services.book_service

# Terminal 3
python -m services.loan_service

# Terminal 4
python main.py
```

Stop the manually started services with Ctrl+C. The default ports are
5001, 5002 and 5003. If any is occupied, close the other application or set
LIBRARY_MEMBER_PORT, LIBRARY_BOOK_PORT and LIBRARY_LOAN_PORT in the environment
of every participating terminal. All three ports must be different.

## Application features

- Register and list members.
- End a membership only when no active loans remain.
- Add books with their title, author and total number of copies.
- List books, including available copies.
- Borrow an available book as an active member.
- Return a book using its loan ID.
- View active and completed loan history.

### Borrowing

1. The client sends the member and book IDs to Loan Service.
2. Loan Service verifies that the member exists through Member Service and
   retrieves the number of copies from Book Service.
3. It checks that the membership has not ended and counts active loans for the
   requested book.
4. If a copy is available, it creates a loan and returns the loan ID.
   Otherwise it returns HTTP 409 Conflict.

### Returning

1. The client sends the loan ID and the new status to Loan Service.
2. Loan Service checks that the loan exists and has not already been returned.
3. It records the return timestamp. Since a returned loan is no longer active,
   one copy becomes available automatically.

### Membership withdrawal

1. The client sends a withdrawal request to Member Service.
2. Member Service checks that the member exists and forwards the request
   to Loan Service.
3. Loan Service checks for active loans. If any remain, the withdrawal fails.
4. Otherwise, Loan Service records the withdrawal. The member profile and
   former loans remain available as history. Subsequent borrowing is refused.

### Data consistency

The number of available copies is computed as total copies minus active loans.
It is not stored separately. Membership withdrawal records and active loan
records are stored together in Loan Service's database, so the rules are
checked and updated atomically with a SQLite write transaction. This prevents
two simultaneous requests from lending the last available copy, and prevents
a borrowing request racing a membership withdrawal from violating the rules.

The member profile is never physically deleted. A member is active when
their registered ID has no withdrawal record; the client displays this state
by combining both services' responses. Repeated withdrawal requests return
the same withdrawal record. Book catalogue entries and member profiles are
retained to preserve historical references.

## REST API

All endpoints are relative to the service's base URL. JSON is used for
request bodies and responses. No request body is needed for GET requests or
withdrawal PUT requests.

| Service | Method and resource | Purpose | Success |
| --- | --- | --- | --- |
| Member | POST /members | Register member | 201 |
| Member | GET /members | List registered profiles | 200 |
| Member | GET /members/{id} | Read a member profile | 200 |
| Member | PUT /members/{id}/withdrawal | End membership | 200 |
| Book | POST /books | Add a book | 201 |
| Book | GET /books | List catalogue | 200 |
| Book | GET /books/{id} | Read book details | 200 |
| Loan | POST /loans | Create a loan | 201 |
| Loan | GET /loans | List loans; optional filters | 200 |
| Loan | GET /loans/{id} | Read a loan | 200 |
| Loan | PATCH /loans/{id} | Return a loan | 200 |
| Loan | GET /withdrawals | List completed withdrawals | 200 |
| Loan | PUT /withdrawals/{member_id} | Record/check withdrawal (used by Member Service) | 200 |

Each service also provides GET /health for startup checks.

**Example request bodies**

Register a member:

```json
{"name": "Amir"}
```

Add a book:

```json
{"title": "Software Engineering", "author": "Ian Sommerville", "total_copies": 1}
```

Borrow a book:

```json
{"member_id": 1, "book_id": 1}
```

Return a loan:

```json
{"status": "returned"}
```

Filter loan history using `GET /loans?status=active&member_id=1`. The available
filters are `status` (all, active, returned), `member_id` and `book_id`.

A business-rule rejection returns HTTP 409 with a JSON error, for example:

```json
{"error": "Return all borrowed books before ending membership."}
```

Other expected errors include 400 for invalid input, 404 for an unknown
resource and 503 when a required service cannot be contacted.

## Manual test

The databases start empty. In the menu:

1. Register two members and add one book with one copy.
2. Borrow the book using the first member's ID. Note the loan ID.
3. Attempt to borrow the same book using the second member: rejected.
4. Attempt to end the first member's membership: rejected.
5. Return the loan using its ID. List books to confirm one copy is available.
6. End the first member's membership: successful.
7. Try to borrow as the withdrawn member: rejected.
8. Borrow as the second member: successful.
9. View the loan history and confirm the earlier loan is retained.

Data survives service restarts. To start over, stop all services and delete
the generated `data/` folder. This permanently deletes the locally stored
members, books, loans and withdrawals.

## Automated tests

```bash
python -m unittest discover -s tests -v
```

The integration tests launch real HTTP servers on temporary ports with
temporary databases. They cover normal workflows, invalid requests, unavailable
stock, duplicate returns, membership restrictions, concurrent borrowing and
withdrawal, and persistence after restarting services.

## Project structure

```text
LibraryManagementREST/
    main.py
    run_all.py
    config.py
    requirements.txt
    README.md
    services/
        __init__.py
        common.py
        member_service.py
        book_service.py
        loan_service.py
    tests/
        test_integration.py
```

## Scope

This is a local educational project for a library operator. It does not include
authentication, remote deployment, fines, due dates, reservations, physical
copy barcodes, reactivation of ended memberships or catalogue deletion.
Different members may share the same name; IDs identify records. A member
may borrow more than one copy of a title when stock permits. For simplicity,
a book's total number of copies is fixed at registration.
