from fastapi import FastAPI,HTTPException 
import requests
from starlette.middleware.cors import CORSMiddleware

app= FastAPI(title="library service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
BOOK_SERVICE_URL = "http://127.0.0.1:8001"

@app.get("/")
def home():
    return {"message":"Welcome to library service"}

@app.get("/book/{book_id}")
def get_library_book(book_id:int):
    try:
        response=requests.get(
            f"{BOOK_SERVICE_URL}/book/{book_id}",
            timeout=5
        )
    except requests.exceptions.RequestException:
        raise HTTPException(
            status_code=503,
            detail="سرویس کتاب موجود نیست"
        )    

    if response.status_code == 404:
            raise HTTPException(
                status_code=404,
                detail="کتاب پیدا نشد"
            )
            
    response.raise_for_status()
    book = response.json()
    return{
                "message": "اطلاعات کتاب",
                "name":book["name"],
                "author":book["author"],
                "available":book["available"]
            }
@app.get("/books")
def get_library_books():
    try:
        response = requests.get(
            f"{BOOK_SERVICE_URL}/books",
            timeout=5
        )
    except requests.exceptions.RequestException:
        raise HTTPException(
            status_code=503,
            detail="سرویس کتاب موجود نیست"
        )

    response.raise_for_status()
    return response.json()


@app.get("/books/search")
def search_library_books(query: str):
    try:
        response = requests.get(
            f"{BOOK_SERVICE_URL}/books/search",
            params={"query": query},
            timeout=5
        )
    except requests.exceptions.RequestException:
        raise HTTPException(
            status_code=503,
            detail="سرویس کتاب موجود نیست"
        )

    response.raise_for_status()
    return response.json()