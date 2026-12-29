from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


class Product(BaseModel):
    name: str
    kind: str
    power: int
    price: int
    info: str


class SellRequest(BaseModel):
    items: dict[str, int]


class SellResponse(BaseModel):
    sold: dict[str, int]
    coins: int


class BuyRequest(BaseModel):
    product: str
    coins: int


class ShopService:
    ORE_PRICES = {"stone": 1, "coal": 2, "iron": 5, "gold": 12, "diamond": 40}
    PRODUCTS = [
        Product(name="Iron Pickaxe", kind="pickaxe", power=1, price=40, info="2 ores per hit"),
        Product(name="Knight Shield", kind="shield", power=2, price=60, info="Blocks more damage"),
        Product(name="Gold Pickaxe", kind="pickaxe", power=2, price=150, info="3 ores per hit"),
    ]

    def offer(self, items: dict[str, int]) -> SellResponse:
        sold = {name: n for name, n in items.items() if name in self.ORE_PRICES and n > 0}
        coins = sum(self.ORE_PRICES[name] * n for name, n in sold.items())
        return SellResponse(sold=sold, coins=coins)

    def find(self, name: str) -> Product | None:
        return next((p for p in self.PRODUCTS if p.name == name), None)


app = FastAPI(title="Shop Service", description="Prices for ores and tools.")
shop = ShopService()


@app.get("/catalog")
def catalog() -> dict:
    return {"buys": shop.ORE_PRICES, "sells": shop.PRODUCTS}


@app.post("/sell")
def sell(request: SellRequest) -> SellResponse:
    return shop.offer(request.items)


@app.post("/buy")
def buy(request: BuyRequest) -> Product:
    product = shop.find(request.product)
    if product is None:
        raise HTTPException(404, "The shop does not sell that")
    if request.coins < product.price:
        raise HTTPException(409, f"You need {product.price} coins for the {product.name}")
    return product


@app.get("/health")
def health() -> dict:
    return {"service": "shop", "status": "UP"}
