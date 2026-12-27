"""TaskMart API gateway."""

from contextlib import asynccontextmanager
from datetime import datetime, timezone

import uvicorn
from fastapi import FastAPI

from database import init_db
from services.inventory.main import app as inventory_app
from services.notification.main import app as notification_app
from services.order.main import app as order_app
from services.product.main import app as product_app
from services.user.main import app as user_app


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="TaskMart",
    description="سامانه‌ی فروشگاه و مدیریت وظیفه با معماری سرویس‌گرا",
    version="1.0.0",
    lifespan=lifespan,
)

app.mount("/api/v1/users", user_app)
app.mount("/api/v1/products", product_app)
app.mount("/api/v1/orders", order_app)
app.mount("/api/v1/inventory", inventory_app)
app.mount("/api/v1/notifications", notification_app)


@app.get("/")
async def root():
    return {"name": "TaskMart", "version": app.version}


@app.get("/health")
async def health():
    return {
        "service": "api-gateway",
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
