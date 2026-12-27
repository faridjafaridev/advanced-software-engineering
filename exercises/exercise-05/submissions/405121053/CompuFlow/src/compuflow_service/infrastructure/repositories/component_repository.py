"""
Component repository implementation.
Implements CRUD and search operations for components.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import select, or_, and_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from compuflow_service.contracts.interfaces import IComponentRepository
from compuflow_service.domain.models import Component, ComponentStatus, ComponentType


class ComponentRepository(IComponentRepository):
    """Repository for component persistence."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self._session = session

    async def get_by_id(self, component_id: str) -> Component | None:
        """Get a component by its ID."""
        stmt = select(Component).where(Component.id == component_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_namespace_name(self, namespace: str, name: str) -> Component | None:
        """Get a component by namespace and name."""
        stmt = select(Component).where(
            and_(Component.namespace == namespace, Component.name == name)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def list(
        self,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> list[Component]:
        """List components with pagination."""
        valid_sort_fields = ["created_at", "updated_at", "name", "type", "status"]
        sort_field = sort_by if sort_by in valid_sort_fields else "created_at"

        stmt = select(Component)

        if sort_order == "asc":
            stmt = stmt.order_by(getattr(Component, sort_field).asc())
        else:
            stmt = stmt.order_by(getattr(Component, sort_field).desc())

        stmt = stmt.limit(limit).offset(offset)

        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def search(
        self,
        query: str | None = None,
        component_type: ComponentType | None = None,
        status: ComponentStatus | None = None,
        namespace: str | None = None,
        author: str | None = None,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> list[Component]:
        """Search components with filters."""
        stmt = select(Component)

        filters = []
        if query:
            filters.append(
                or_(
                    Component.name.ilike(f"%{query}%"),
                    Component.description.ilike(f"%{query}%"),
                    Component.namespace.ilike(f"%{query}%"),
                )
            )
        if component_type:
            filters.append(Component.type == component_type)
        if status:
            filters.append(Component.status == status)
        if namespace:
            filters.append(Component.namespace == namespace)
        if author:
            filters.append(Component.author == author)

        if filters:
            stmt = stmt.where(and_(*filters))

        valid_sort_fields = ["created_at", "updated_at", "name", "type", "status"]
        sort_field = sort_by if sort_by in valid_sort_fields else "created_at"

        if sort_order == "asc":
            stmt = stmt.order_by(getattr(Component, sort_field).asc())
        else:
            stmt = stmt.order_by(getattr(Component, sort_field).desc())

        stmt = stmt.limit(limit).offset(offset)

        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, component: Component) -> Component:
        """Create a new component."""
        self._session.add(component)
        await self._session.commit()
        await self._session.refresh(component)
        return component

    async def update(self, component_id: str, updates: dict[str, Any]) -> Component | None:
        """Update a component."""
        stmt = select(Component).where(Component.id == component_id)
        result = await self._session.execute(stmt)
        component = result.scalar_one_or_none()
        if component is None:
            return None

        for field, value in updates.items():
            if hasattr(component, field) and value is not None:
                setattr(component, field, value)

        await self._session.commit()
        await self._session.refresh(component)
        return component

    async def delete(self, component_id: str) -> bool:
        """Delete a component."""
        stmt = select(Component).where(Component.id == component_id)
        result = await self._session.execute(stmt)
        component = result.scalar_one_or_none()
        if component is None:
            return False

        await self._session.delete(component)
        await self._session.commit()
        return True

    async def count(self) -> int:
        """Get total count of components."""
        stmt = select(func.count(Component.id))
        result = await self._session.execute(stmt)
        return result.scalar_one()
