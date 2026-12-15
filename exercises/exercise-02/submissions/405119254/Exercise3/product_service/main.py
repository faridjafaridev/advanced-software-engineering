from fastapi import FastAPI, HTTPException

app = FastAPI(title="Product Service")

PRODUCTS = {
    1: {"id": 1, "name": "Keyboard", "price": 750000, "stock": 12},
    2: {"id": 2, "name": "Mouse", "price": 350000, "stock": 20},
    3: {"id": 3, "name": "Monitor", "price": 6500000, "stock": 5},
}


@app.get("/health")
def health():
    return {"service": "product-service", "status": "running"}


@app.get("/products/{product_id}")
def get_product(product_id: int):
    product = PRODUCTS.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
