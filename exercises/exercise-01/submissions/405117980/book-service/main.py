
from fastapi import FastAPI, HTTPException 
app = FastAPI(title="Book Service")
books ={
    1:{
        "id":1,
        "name":"آبنبات دارچینی",
        "author":"مهرداد صدقی",
        "category":"طنز",
        "available": True
    },
    2:{
        "id":2,
        "name":"خاکسپاری دوم بانوی مرگ",
        "category":"داستان",
        "author":"نیما اکبرخانی",
        "available":False
    },
    3:{
        "id":3,
        "name":"حیدر",
        "author":"آزاده اسکندری ",
        "category":"رمان",
        "available": True
    }  ,
    
    4:{
        "id":4,
        "name":"کیمیاگر",
        "author":"پائولو کوئیلو ",
        "category":"رمان",
        "available":False
    } ,

    5:{
        "id":5,
        "name":"زنی با روسری گلدار",
        "author":"سهیل محمودی ",
        "category":"شعر",
        "available":True
    } ,
    6:{
        "id":6,
        "name":"ملت عشق ",
        "author":"الیف شافاک ",
        "category":"رمان",
        "available":False
    } 
}
@app.get("/")
def home():
    return{"message":"welcome to book service"}

@app.get("/books")
def get_all_books():
    return list(books.values())


@app.get("/books/search")
def search_books(query: str):
    result = []

    for book in books.values():
        if query in book["name"] or query in book["author"]:
            result.append(book)

    return result

@app.get("/book/{book_id}")
def get_book(book_id:int):
    if book_id not in books:
        raise HTTPException(
            status_code=404,
            detail="پیدا نشد"
        )
    return books[book_id]