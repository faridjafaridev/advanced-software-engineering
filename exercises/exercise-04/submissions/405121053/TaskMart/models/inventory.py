"""Inventory Service models."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class InventoryAdjustment(BaseModel):
    product_id: int
    quantity_delta: int


class InventoryResponse(BaseModel):
    product_id: int
    quantity_available: int
    quantity_reserved: int
    quantity_on_order: int
    low_stock_threshold: int = 10
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReservationCreate(BaseModel):
    product_id: int
    user_id: int
    quantity: int = Field(ge=1)


class ReservationResponse(BaseModel):
    reservation_id: int = Field(validation_alias="id")
    product_id: int
    quantity: int
    expires_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InventoryHealthCheck(BaseModel):
    service: str = "inventory-service"
    status: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
