"""Product Service models."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from db_models.product import ProductCategory, ProductStatus


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    price: Decimal = Field(decimal_places=2, ge=0)
    category: ProductCategory
    sku: str | None = Field(default=None, max_length=50)
    weight_kg: Decimal | None = Field(default=Decimal("0"), ge=0)
    dimensions: str | None = Field(default=None, max_length=100)


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    price: Decimal | None = Field(default=None, decimal_places=2, ge=0)
    category: ProductCategory | None = None
    status: ProductStatus | None = None
    sku: str | None = Field(default=None, max_length=50)


class ProductResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    price: Decimal
    category: ProductCategory
    status: ProductStatus = ProductStatus.ACTIVE
    sku: str | None = None
    weight_kg: Decimal | None = None
    dimensions: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProductHealthCheck(BaseModel):
    service: str = "product-service"
    status: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
