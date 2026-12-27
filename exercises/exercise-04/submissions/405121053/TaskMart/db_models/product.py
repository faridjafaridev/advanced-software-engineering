"""Product database model."""

from enum import Enum as PyEnum

from sqlalchemy import Column, DateTime, Enum, Integer, Numeric, String, Text, func
from sqlalchemy.orm import relationship

from database import Base


class ProductCategory(str, PyEnum):
    ELECTRONICS = "electronics"
    CLOTHING = "clothing"
    BOOKS = "books"
    HOME = "home"
    SPORTS = "sports"
    OTHER = "other"


class ProductStatus(str, PyEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISCONTINUED = "discontinued"


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    category = Column(Enum(ProductCategory), nullable=False)
    status = Column(Enum(ProductStatus), default=ProductStatus.ACTIVE, nullable=False)
    sku = Column(String(50), unique=True, nullable=True, index=True)
    weight_kg = Column(Numeric(6, 2), default=0)
    dimensions = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    order_items = relationship("OrderItem", back_populates="product")
    inventory = relationship("Inventory", back_populates="product", uselist=False)

    def __repr__(self) -> str:
        return f"<Product(id={self.id}, name={self.name})>"
