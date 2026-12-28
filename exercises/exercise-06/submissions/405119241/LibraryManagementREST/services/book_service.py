"""Book Service: the book catalogue and total number of copies."""
from flask import Flask

from config import HOST, BOOK_PORT
from services.common import (
    APIError, configure, database, json_body, positive_integer, required_text,
)

app = Flask(__name__)
configure(app)
DB = "books.db"


def init_db():
    with database(DB) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                total_copies INTEGER NOT NULL CHECK (total_copies > 0)
            )
        """)


@app.post("/books")
def add_book():
    data = json_body()
    title = required_text(data, "title")
    author = required_text(data, "author")
    total_copies = positive_integer(data, "total_copies")

    with database(DB, write=True) as db:
        cursor = db.execute(
            "INSERT INTO books(title, author, total_copies) VALUES (?, ?, ?)",
            (title, author, total_copies),
        )
        book_id = cursor.lastrowid

    return {
        "id": book_id,
        "title": title,
        "author": author,
        "total_copies": total_copies,
    }, 201


@app.get("/books")
def list_books():
    with database(DB) as db:
        rows = db.execute("SELECT * FROM books ORDER BY id").fetchall()
    return [dict(row) for row in rows]


@app.get("/books/<int:book_id>")
def get_book(book_id):
    positive_integer({"book_id": book_id}, "book_id")
    with database(DB) as db:
        book = db.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    if book is None:
        raise APIError("Book not found.", 404)
    return dict(book)


if __name__ == "__main__":
    init_db()
    app.run(host=HOST, port=BOOK_PORT, threaded=True)
