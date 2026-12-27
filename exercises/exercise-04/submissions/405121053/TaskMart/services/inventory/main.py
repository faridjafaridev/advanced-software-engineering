"""Inventory service."""

from datetime import datetime, timedelta, timezone

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from db_models.inventory import Inventory, InventoryReservation
from db_models.product import Product
from models.inventory import (
    InventoryAdjustment,
    InventoryResponse,
    ReservationCreate,
    ReservationResponse,
)

app = FastAPI(title="Inventory Service", version="1.0.0")


@app.get("/health")
async def health():
    return {"service": "inventory-service", "status": "active"}


@app.get("/inventory/{product_id}", response_model=InventoryResponse)
async def get_inventory(product_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Inventory).where(Inventory.product_id == product_id)
    )
    inv = result.scalar_one_or_none()
    if not inv:
        result = await db.execute(select(Product).where(Product.id == product_id))
        if not result.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Product not found")
        inv = Inventory(product_id=product_id, quantity_available=0)
        db.add(inv)
        await db.commit()
        await db.refresh(inv)
    return inv


@app.post("/inventory/adjust", response_model=InventoryResponse)
async def adjust_inventory(
    adjust: InventoryAdjustment, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Inventory).where(Inventory.product_id == adjust.product_id)
    )
    inv = result.scalar_one_or_none()
    if not inv:
        raise HTTPException(status_code=404, detail="Inventory not found for product")
    inv.quantity_available += adjust.quantity_delta
    await db.commit()
    await db.refresh(inv)
    return inv


@app.post("/inventory/reserve", response_model=ReservationResponse)
async def reserve_stock(reserve: ReservationCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Inventory).where(
            Inventory.product_id == reserve.product_id,
            Inventory.quantity_available >= reserve.quantity,
        )
    )
    inv = result.scalar_one_or_none()
    if not inv:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    reservation = InventoryReservation(
        product_id=reserve.product_id,
        user_id=reserve.user_id,
        quantity=reserve.quantity,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
    )
    inv.quantity_available -= reserve.quantity
    inv.quantity_reserved += reserve.quantity
    db.add(reservation)
    db.add(inv)
    await db.commit()
    await db.refresh(reservation)
    return reservation


@app.get("/inventory/check/{product_id}/available")
async def check_availability(
    product_id: int, quantity: int, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Inventory).where(
            Inventory.product_id == product_id, Inventory.quantity_available >= quantity
        )
    )
    return {"available": result.scalar_one_or_none() is not None}
