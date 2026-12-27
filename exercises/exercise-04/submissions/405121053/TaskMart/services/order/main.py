"""Order service."""

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database import get_db
from db_models.inventory import Inventory
from db_models.order import Order, OrderItem
from db_models.product import Product
from models.order import OrderCreate, OrderResponse, OrderStatusUpdate

app = FastAPI(title="Order Service", version="1.0.0")


@app.get("/health")
async def health():
    return {"service": "order-service", "status": "active"}


@app.post("/orders", response_model=OrderResponse, status_code=201)
async def create_order(order: OrderCreate, db: AsyncSession = Depends(get_db)):
    db_order = Order(user_id=order.user_id)
    db.add(db_order)
    await db.flush()
    total = 0
    for item in order.items:
        result = await db.execute(
            select(Inventory, Product)
            .where(
                Inventory.product_id == item.product_id,
                Inventory.quantity_available >= item.quantity,
            )
            .join(Product)
        )
        row = result.first()
        if not row:
            await db.rollback()
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for product {item.product_id}",
            )
        inv, prod = row
        inv.quantity_available -= item.quantity
        inv.quantity_reserved += item.quantity
        db_item = OrderItem(
            order_id=db_order.id,
            product_id=item.product_id,
            product_name=prod.name,
            quantity=item.quantity,
            unit_price=prod.price,
            total_price=prod.price * item.quantity,
        )
        db.add(db_item)
        total += db_item.total_price
    db_order.total_amount = total
    await db.commit()
    return await get_order(db_order.id, db)


@app.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Order).where(Order.id == order_id).options(selectinload(Order.items))
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.patch("/orders/{order_id}/status", response_model=OrderResponse)
async def update_status(
    order_id: int, update: OrderStatusUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    order.status = update.status
    await db.commit()
    return await get_order(order_id, db)
