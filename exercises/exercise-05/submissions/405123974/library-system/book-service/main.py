from fastapi import FastAPI, HTTPException

app = FastAPI()

books = [
    {"id": 1, "title": "Clean Code", "available": True},
    {"id": 2, "title": "The Pragmatic Programmer", "available": True},
    {"id": 3, "title": "Design Patterns", "available": False},
]

@app.get("/books")
def get_books():
    return books

@app.get("/books/{book_id}")
def get_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book

    raise HTTPException(status_code=404, detail="Book not found")
