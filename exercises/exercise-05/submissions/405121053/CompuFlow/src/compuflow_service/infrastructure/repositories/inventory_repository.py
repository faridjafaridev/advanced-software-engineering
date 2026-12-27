"""
Inventory repository implementation.
Implements inventory item persistence with stock management.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import select, and_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from compuflow_service.contracts.interfaces import IInventoryRepository
from compuflow_service.domain.models import InventoryItem


class InventoryRepository(IInventoryRepository):
    """Repository for inventory item persistence."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self._session = session

    async def get_by_id(self, item_id: str) -> InventoryItem | None:
        """Get an inventory item by its ID."""
        stmt = select(InventoryItem).where(InventoryItem.id == item_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_sku(self, sku: str) -> InventoryItem | None:
        """Get an inventory item by SKU."""
        stmt = select(InventoryItem).where(InventoryItem.sku == sku)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def list(
        self,
        component_id: str | None = None,
        status: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[InventoryItem]:
        """List inventory items with optional filters."""
        stmt = select(InventoryItem)

        filters = []
        if component_id:
            filters.append(InventoryItem.component_id == component_id)
        if status:
            filters.append(InventoryItem.status == status)

        if filters:
            stmt = stmt.where(and_(*filters))

        stmt = stmt.order_by(desc(InventoryItem.created_at)).limit(limit).offset(offset)

        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, item: InventoryItem) -> InventoryItem:
        """Create a new inventory item."""
        self._session.add(item)
        await self._session.commit()
        await self._session.refresh(item)
        return item

    async def update_quantity(self, item_id: str, quantity: int) -> InventoryItem | None:
        """Update the quantity of an inventory item."""
        return await self._update_field(item_id, "quantity", quantity)

    async def update_status(self, item_id: str, status: str) -> InventoryItem | None:
        """Update the status of an inventory item."""
        return await self._update_field(item_id, "status", status)

    async def _update_field(self, item_id: str, field: str, value: Any) -> InventoryItem | None:
        """Helper to update a field on an inventory item."""
        stmt = select(InventoryItem).where(InventoryItem.id == item_id)
        result = await self._session.execute(stmt)
        item = result.scalar_one_or_none()
        if item is None:
            return None

        setattr(item, field, value)
        await self._session.commit()
        await self._session.refresh(item)
        return item

    async def delete(self, item_id: str) -> bool:
        """Delete an inventory item."""
        stmt = select(InventoryItem).where(InventoryItem.id == item_id)
        result = await self._session.execute(stmt)
        item = result.scalar_one_or_none()
        if item is None:
            return False

        await self._session.delete(item)
        await self._session.commit()
        return True

    async def count(self) -> int:
        """Get total count of inventory items."""
        stmt = select(func.count(InventoryItem.id))
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def get_by_component(self, component_id: str) -> list[InventoryItem]:
        """Get all inventory items for a component."""
        stmt = (
            select(InventoryItem)
            .where(InventoryItem.component_id == component_id)
            .order_by(desc(InventoryItem.created_at))
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_low_stock(self, threshold: int = 10) -> list[InventoryItem]:
        """Get items with stock below threshold."""
        stmt = (
            select(InventoryItem)
            .where(InventoryItem.quantity < threshold)
            .order_by(InventoryItem.quantity.asc())
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_location(self, location: str) -> list[InventoryItem]:
        """Get items stored at a specific location."""
        stmt = (
            select(InventoryItem)
            .where(InventoryItem.location == location)
            .order_by(InventoryItem.component_id)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())
