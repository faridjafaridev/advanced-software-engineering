"""Member Service: registration, member records and membership withdrawal."""
from flask import Flask

from config import HOST, MEMBER_PORT, LOAN_URL
from services.common import (
    APIError, api_request, configure, database, json_body, positive_integer, required_text,
)

app = Flask(__name__)
configure(app)
DB = "members.db"


def init_db():
    with database(DB) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            )
        """)


def find_member(member_id):
    positive_integer({"member_id": member_id}, "member_id")
    with database(DB) as db:
        member = db.execute(
            "SELECT * FROM members WHERE id = ?", (member_id,)
        ).fetchone()
    if member is None:
        raise APIError("Member not found.", 404)
    return dict(member)


@app.post("/members")
def register_member():
    name = required_text(json_body(), "name")
    with database(DB, write=True) as db:
        cursor = db.execute("INSERT INTO members(name) VALUES (?)", (name,))
        member_id = cursor.lastrowid
    return {"id": member_id, "name": name}, 201


@app.get("/members")
def list_members():
    with database(DB) as db:
        rows = db.execute("SELECT * FROM members ORDER BY id").fetchall()
    return [dict(row) for row in rows]


@app.get("/members/<int:member_id>")
def get_member(member_id):
    return find_member(member_id)


@app.put("/members/<int:member_id>/withdrawal")
def withdraw_member(member_id):
    find_member(member_id)
    # Loan Service checks for active loans and records the withdrawal
    # in the same database transaction. The member record remains for history.
    return api_request("PUT", f"{LOAN_URL}/withdrawals/{member_id}")


if __name__ == "__main__":
    init_db()
    app.run(host=HOST, port=MEMBER_PORT, threaded=True)
