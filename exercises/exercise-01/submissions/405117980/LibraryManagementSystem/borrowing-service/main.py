from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Borrowing Service")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
BOOK_SERVICE_URL = "http://127.0.0.1:8001"
USER_SERVICE_URL = "http://127.0.0.1:8002"


class BorrowRequest(BaseModel):
    id: int
    user_id: int
    book_id: int


borrowings = {}


@app.get("/")
def home():
    return {"message": "Welcome to Borrowing Service"}


@app.post("/borrowings")
def borrow_book(request: BorrowRequest):

    if request.id in borrowings:
        raise HTTPException(status_code=409, detail="Borrowing already exists")

    try:
        user_response = requests.get(
            f"{USER_SERVICE_URL}/users/{request.user_id}",
            timeout=5
        )

        book_response = requests.get(
            f"{BOOK_SERVICE_URL}/books/{request.book_id}",
            timeout=5
        )

    except requests.RequestException:
        raise HTTPException(
            status_code=503,
            detail="One of the services is unavailable"
        )

    if user_response.status_code == 404:
        raise HTTPException(status_code=404, detail="User not found")

    if book_response.status_code == 404:
        raise HTTPException(status_code=404, detail="Book not found")

    user_response.raise_for_status()
    book_response.raise_for_status()

    book = book_response.json()

    if not book["available"]:
        raise HTTPException(status_code=409, detail="Book is not available")

    book["available"] = False

    try:
        update_response = requests.put(
            f"{BOOK_SERVICE_URL}/books/{request.book_id}",
            json=book,
            timeout=5
        )
        update_response.raise_for_status()

    except requests.RequestException:
        raise HTTPException(
            status_code=503,
            detail="Could not update book availability"
        )

    borrowing = {
        "id": request.id,
        "user_id": request.user_id,
        "book_id": request.book_id,
        "status": "active"
    }

    borrowings[request.id] = borrowing

    return {
        "message": "Book borrowed successfully",
        "borrowing": borrowing
    }


@app.get("/borrowings")
def get_borrowings():
    return list(borrowings.values())


@app.get("/borrowings/{borrowing_id}")
def get_borrowing(borrowing_id: int):

    if borrowing_id not in borrowings:
        raise HTTPException(status_code=404, detail="Borrowing not found")

    return borrowings[borrowing_id]


@app.post("/borrowings/{borrowing_id}/return")
def return_book(borrowing_id: int):

    if borrowing_id not in borrowings:
        raise HTTPException(status_code=404, detail="Borrowing not found")

    borrowing = borrowings[borrowing_id]

    if borrowing["status"] == "returned":
        raise HTTPException(status_code=409, detail="Book already returned")

    try:
        book_response = requests.get(
            f"{BOOK_SERVICE_URL}/books/{borrowing['book_id']}",
            timeout=5
        )
        book_response.raise_for_status()

        book = book_response.json()
        book["available"] = True

        update_response = requests.put(
            f"{BOOK_SERVICE_URL}/books/{borrowing['book_id']}",
            json=book,
            timeout=5
        )
        update_response.raise_for_status()

    except requests.RequestException:
        raise HTTPException(
            status_code=503,
            detail="Could not communicate with Book Service"
        )

    borrowing["status"] = "returned"

    return {
        "message": "Book returned successfully",
        "borrowing": borrowing
    }