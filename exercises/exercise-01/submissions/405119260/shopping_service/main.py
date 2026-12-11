from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import requests

from shopping_service.product_client import ProductClient
from shopping_service.shopping_service import ShoppingService


app = FastAPI(title="Shopping Service")


product_client = ProductClient()

shopping_service = ShoppingService(product_client)


class CartRequest(BaseModel):

    product_id: int
    quantity: int = Field(gt=0)


@app.get("/")
def home():

    return {"message": "Shopping Service is running"}


@app.post("/cart")
def add_to_cart(request: CartRequest):

    try:

        return shopping_service.add_to_cart(
            request.product_id,
            request.quantity
        )

    except requests.RequestException:

        raise HTTPException(
            status_code=503,
            detail="Product Service is unavailable"
        )


@app.get("/cart")
def get_cart():

    return {
        "items": shopping_service.get_cart(),
        "total": shopping_service.calculate_total()
    }


@app.post("/orders")
def create_order():

    order = shopping_service.create_order()

    if order is None:

        raise HTTPException(
            status_code=400,
            detail="Shopping cart is empty"
        )

    return order


@app.get("/orders")
def get_orders():

    return shopping_service.get_orders()