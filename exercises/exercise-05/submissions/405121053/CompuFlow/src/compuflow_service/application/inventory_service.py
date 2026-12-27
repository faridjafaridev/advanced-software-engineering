"""
Inventory service for managing component inventory.
Implements inventory management patterns for the component catalog.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from compuflow_service.contracts.dtos import (
    InventoryItemCreateDTO,
    InventoryItemResponseDTO,
    InventoryListResponseDTO,
)
from compuflow_service.domain.models import InventoryItem, Component


class InventoryService:
    """
    Service for inventory management operations.

    Handles inventory item CRUD and stock level management.
    """

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self._session = session

    async def create_item(self, data: InventoryItemCreateDTO) -> InventoryItemResponseDTO:
        """Create a new inventory item."""
        item = InventoryItem(
            component_id=data.component_id,
            component_version_id=data.component_version_id,
            sku=data.sku,
            quantity=data.quantity,
            location=data.location,
            extra_data=data.metadata,
        )
        self._session.add(item)
        await self._session.commit()
        await self._session.refresh(item)
        return self._to_dto(item)

    async def get(self, item_id: str) -> InventoryItemResponseDTO | None:
        """Get an inventory item by ID."""
        stmt = select(InventoryItem).where(InventoryItem.id == item_id)
        result = await self._session.execute(stmt)
        item = result.scalar_one_or_none()
        if item:
            return self._to_dto(item)
        return None

    async def get_by_sku(self, sku: str) -> InventoryItemResponseDTO | None:
        """Get an inventory item by SKU."""
        stmt = select(InventoryItem).where(InventoryItem.sku == sku)
        result = await self._session.execute(stmt)
        item = result.scalar_one_or_none()
        if item:
            return self._to_dto(item)
        return None

    async def update(self, item_id: str, updates: dict[str, Any]) -> InventoryItemResponseDTO | None:
        """Update an inventory item."""
        stmt = select(InventoryItem).where(InventoryItem.id == item_id)
        result = await self._session.execute(stmt)
        item = result.scalar_one_or_none()
        if item is None:
            return None

        for field, value in updates.items():
            if hasattr(item, field) and value is not None:
                setattr(item, field, value)

        await self._session.commit()
        await self._session.refresh(item)
        return self._to_dto(item)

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

    async def list(
        self,
        component_id: str | None = None,
        status: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[InventoryItemResponseDTO], int]:
        """List inventory items with optional filters."""
        stmt = select(InventoryItem)

        filters = []
        if component_id:
            filters.append(InventoryItem.component_id == component_id)
        if status:
            filters.append(InventoryItem.status == status)

        if filters:
            stmt = stmt.where(and_(*filters))

        stmt = stmt.order_by(InventoryItem.created_at.desc()).limit(limit).offset(offset)

        count_stmt = select(func.count(InventoryItem.id))
        if filters:
            count_stmt = count_stmt.where(and_(*filters))

        count_result = await self._session.execute(count_stmt)
        total_count = count_result.scalar_one()

        result = await self._session.execute(stmt)
        items = result.scalars().all()

        dtos = [self._to_dto(i) for i in items]
        return dtos, total_count

    async def get_paginated(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> InventoryListResponseDTO:
        """Get paginated list of all inventory items."""
        items, total_count = await self.list(limit=limit, offset=offset)

        total_pages = (total_count + limit - 1) // limit if total_count > 0 else 1

        return InventoryListResponseDTO(
            items=items,
            total_count=total_count,
            page=(offset // limit) + 1 if limit > 0 else 0,
            page_size=limit,
            total_pages=total_pages,
        )

    async def update_quantity(self, item_id: str, quantity: int) -> InventoryItemResponseDTO | None:
        """Update the quantity of an inventory item."""
        return await self.update(item_id, {"quantity": quantity})

    async def increment_quantity(self, item_id: str, amount: int) -> InventoryItemResponseDTO | None:
        """Increment the quantity of an inventory item."""
        stmt = select(InventoryItem).where(InventoryItem.id == item_id)
        result = await self._session.execute(stmt)
        item = result.scalar_one_or_none()
        if item is None:
            return None

        item.quantity = max(0, item.quantity + amount)
        item.last_stocked_at = datetime.utcnow()
        await self._session.commit()
        await self._session.refresh(item)
        return self._to_dto(item)

    async def decrement_quantity(self, item_id: str, amount: int) -> InventoryItemResponseDTO | None:
        """Decrement the quantity of an inventory item."""
        stmt = select(InventoryItem).where(InventoryItem.id == item_id)
        result = await self._session.execute(stmt)
        item = result.scalar_one_or_none()
        if item is None:
            return None

        item.quantity = max(0, item.quantity - amount)
        await self._session.commit()
        await self._session.refresh(item)
        return self._to_dto(item)

    async def reserve(self, item_id: str, quantity: int) -> bool:
        """Reserve inventory items (deduct quantity)."""
        stmt = select(InventoryItem).where(InventoryItem.id == item_id)
        result = await self._session.execute(stmt)
        item = result.scalar_one_or_none()
        if item is None or item.quantity < quantity:
            return False

        item.quantity -= quantity
        await self._session.commit()
        return True

    async def release(self, item_id: str, quantity: int) -> bool:
        """Release reserved inventory items."""
        stmt = select(InventoryItem).where(InventoryItem.id == item_id)
        result = await self._session.execute(stmt)
        item = result.scalar_one_or_none()
        if item is None:
            return False

        item.quantity += quantity
        await self._session.commit()
        return True

    async def update_status(
        self,
        item_id: str,
        status: str,
    ) -> InventoryItemResponseDTO | None:
        """Update inventory item status."""
        return await self.update(item_id, {"status": status})

    async def get_by_component(self, component_id: str) -> list[InventoryItemResponseDTO]:
        """Get all inventory items for a component."""
        stmt = select(InventoryItem).where(
            InventoryItem.component_id == component_id
        ).order_by(InventoryItem.created_at.desc())

        result = await self._session.execute(stmt)
        items = result.scalars().all()

        return [self._to_dto(i) for i in items]

    async def get_stock_summary(self, component_id: str) -> dict[str, Any]:
        """Get stock summary for a component."""
        items, _ = await self.get_by_component(component_id)

        total_quantity = sum(i.quantity for i in items)
        available_items = [i for i in items if i.status == "available" and i.quantity > 0]
        reserved_items = [i for i in items if i.status == "reserved"]

        return {
            "component_id": component_id,
            "total_items": len(items),
            "total_quantity": total_quantity,
            "available_count": len(available_items),
            "reserved_count": len(reserved_items),
            "total_reserved": sum(i.quantity for i in reserved_items),
        }

    def _to_dto(self, item: InventoryItem) -> InventoryItemResponseDTO:
        """Convert inventory item entity to DTO."""
        return InventoryItemResponseDTO(
            id=item.id,
            component_id=item.component_id,
            component_version_id=item.component_version_id,
            sku=item.sku,
            quantity=item.quantity,
            location=item.location,
            status=item.status,
            acquired_at=item.acquired_at,
            last_stocked_at=item.last_stocked_at,
            metadata=item.extra_data or {},
            created_at=item.created_at,
            updated_at=item.updated_at,
        )
