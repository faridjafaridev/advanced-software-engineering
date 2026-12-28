"""Loan Service: borrowing, returning, and safe membership withdrawal."""
from datetime import datetime, timezone

from flask import Flask, request

from config import HOST, LOAN_PORT, BOOK_URL, MEMBER_URL
from services.common import (
    APIError, api_request, configure, database, json_body, positive_integer,
)

app = Flask(__name__)
configure(app)
DB = "loans.db"


def init_db():
    with database(DB) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS loans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                member_id INTEGER NOT NULL,
                book_id INTEGER NOT NULL,
                borrowed_at TEXT NOT NULL,
                returned_at TEXT
            );

            CREATE TABLE IF NOT EXISTS withdrawals (
                member_id INTEGER PRIMARY KEY,
                withdrawn_at TEXT NOT NULL
            );
        """)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def loan_data(row):
    data = dict(row)
    data["status"] = "returned" if data["returned_at"] else "active"
    return data


@app.post("/loans")
def borrow_book():
    data = json_body()
    member_id = positive_integer(data, "member_id")
    book_id = positive_integer(data, "book_id")

    # Verify both resources through REST instead of accessing their databases.
    api_request("GET", f"{MEMBER_URL}/members/{member_id}")
    book = api_request("GET", f"{BOOK_URL}/books/{book_id}")

    with database(DB, write=True) as db:
        withdrawn = db.execute(
            "SELECT 1 FROM withdrawals WHERE member_id = ?", (member_id,)
        ).fetchone()
        if withdrawn:
            raise APIError("This membership has ended.", 409)

        active_count = db.execute(
            "SELECT COUNT(*) FROM loans WHERE book_id = ? AND returned_at IS NULL",
            (book_id,),
        ).fetchone()[0]
        if active_count >= book["total_copies"]:
            raise APIError("No available copies of this book.", 409)

        borrowed_at = now()
        cursor = db.execute(
            "INSERT INTO loans(member_id, book_id, borrowed_at) VALUES (?, ?, ?)",
            (member_id, book_id, borrowed_at),
        )
        loan_id = cursor.lastrowid

    return {
        "id": loan_id, "member_id": member_id, "book_id": book_id,
        "borrowed_at": borrowed_at, "returned_at": None, "status": "active",
    }, 201


@app.get("/loans")
def list_loans():
    status = request.args.get("status", "all")
    if status not in ("all", "active", "returned"):
        raise APIError("status must be all, active or returned.")
    query = "SELECT * FROM loans"
    params = []
    filters = []

    for field in ("member_id", "book_id"):
        value = request.args.get(field)
        if value is not None:
            try:
                number = int(value)
            except ValueError:
                raise APIError(f"{field} must be a positive integer.")
            filters.append(f"{field} = ?")
            params.append(positive_integer({field: number}, field))

    if status == "active":
        filters.append("returned_at IS NULL")
    elif status == "returned":
        filters.append("returned_at IS NOT NULL")

    if filters:
        query += " WHERE " + " AND ".join(filters)
    with database(DB) as db:
        rows = db.execute(query + " ORDER BY id", params).fetchall()
    return [loan_data(row) for row in rows]


@app.get("/loans/<int:loan_id>")
def get_loan(loan_id):
    positive_integer({"loan_id": loan_id}, "loan_id")
    with database(DB) as db:
        row = db.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
    if row is None:
        raise APIError("Loan not found.", 404)
    return loan_data(row)


@app.patch("/loans/<int:loan_id>")
def return_book(loan_id):
    positive_integer({"loan_id": loan_id}, "loan_id")
    if json_body().get("status") != "returned":
        raise APIError("The new status must be returned.")

    with database(DB, write=True) as db:
        row = db.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
        if row is None:
            raise APIError("Loan not found.", 404)
        if row["returned_at"] is not None:
            raise APIError("This book has already been returned.", 409)

        db.execute(
            "UPDATE loans SET returned_at = ? WHERE id = ?", (now(), loan_id)
        )
        updated = db.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
    return loan_data(updated)


@app.get("/withdrawals")
def list_withdrawals():
    with database(DB) as db:
        rows = db.execute("SELECT * FROM withdrawals ORDER BY member_id").fetchall()
    return [dict(row) for row in rows]


@app.put("/withdrawals/<int:member_id>")
def record_withdrawal(member_id):
    positive_integer({"member_id": member_id}, "member_id")
    api_request("GET", f"{MEMBER_URL}/members/{member_id}")

    # This is the same write lock used by borrow_book, so a member
    # cannot borrow a new book at the same time as ending membership.
    with database(DB, write=True) as db:
        existing = db.execute(
            "SELECT * FROM withdrawals WHERE member_id = ?", (member_id,)
        ).fetchone()
        if existing:
            return dict(existing)

        active = db.execute("""
            SELECT 1 FROM loans
            WHERE member_id = ? AND returned_at IS NULL
        """, (member_id,)).fetchone()

        if active:
            raise APIError("Return all borrowed books before ending membership.", 409)

        withdrawn_at = now()
        db.execute(
            "INSERT INTO withdrawals(member_id, withdrawn_at) VALUES (?, ?)",
            (member_id, withdrawn_at),
        )
    return {"member_id": member_id, "withdrawn_at": withdrawn_at}


if __name__ == "__main__":
    init_db()
    app.run(host=HOST, port=LOAN_PORT, threaded=True)
