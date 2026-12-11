from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from product_service.product_service import ProductService


app = FastAPI(title="Product Service")

product_service = ProductService()


class ProductRequest(BaseModel):

    name: str
    price: float = Field(gt=0)


@app.get("/")
def home():

    return {"message": "Product Service is running"}


@app.get("/products")
def get_products():

    return product_service.get_all_products()


@app.get("/products/{product_id}")
def get_product(product_id: int):

    product = product_service.get_product(product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


@app.post("/products")
def add_product(request: ProductRequest):

    return product_service.add_product(
        request.name,
        request.price
    )