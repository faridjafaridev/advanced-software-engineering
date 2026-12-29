
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Book Service")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# مدل اطلاعات کتاب
class Book(BaseModel):
    id: int
    title: str
    author: str
    category: str
    available: bool = True


books = {
    1: Book(id=1, title="عشقالگر", author="مارال بابایی ", category="رمان"),
    2: Book(id=2, title="کهکشان نیستی ", author=" محمدهادی اصفهانی", category="داستان"),
    3: Book(id=3, title=" خاکسپاری دوم بانوی مرگ", author="نیما اکبرخانی ", category="رمان"),
}


@app.get("/")
def home():
    return {"message": "Welcome to Book Service"}

# نمایش تمام کتاب‌ها
@app.get("/books")
def get_books():
    return list(books.values())

# نمایش اطلاعات یک کتاب
@app.get("/books/{book_id}")
def get_book(book_id: int):
    if book_id not in books:
        raise HTTPException(status_code=404, detail="Book not found")
    return books[book_id]

# افزودن کتاب جدید
@app.post("/books")
def add_book(book: Book):
    if book.id in books:
        raise HTTPException(status_code=409, detail="Book already exists")
    books[book.id] = book
    return {"message": "Book added successfully", "book": book}

# ویرایش اطلاعات کتاب
@app.put("/books/{book_id}")
def update_book(book_id: int, updated_book: Book):
    if book_id not in books:
        raise HTTPException(status_code=404, detail="Book not found")
    if updated_book.id != book_id:
        raise HTTPException(status_code=400, detail="ID mismatch")
    books[book_id] = updated_book
    return {"message": "Book updated successfully", "book": updated_book}

# حذف کتاب
@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    if book_id not in books:
        raise HTTPException(status_code=404, detail="Book not found")
    del books[book_id]
    return {"message": "Book deleted successfully"}

# جست‌وجوی کتاب
@app.get("/books/search")
def search_books(query: str):
    result = [
        book for book in books.values()
        if query.lower() in book.title.lower()
        or query.lower() in book.author.lower()
    ]
    return result
