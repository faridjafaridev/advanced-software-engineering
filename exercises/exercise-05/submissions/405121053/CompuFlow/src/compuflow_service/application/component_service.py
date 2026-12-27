"""
Component service for managing component lifecycle.
Implements service layer with CQRS-like patterns.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from compuflow_service.contracts.dtos import (
    ComponentCreateDTO,
    ComponentResponseDTO,
    ComponentSearchRequestDTO,
)
from compuflow_service.domain.models import Component, ComponentStatus, ComponentType


class ComponentService:
    """
    Service for component management operations.

    Handles component CRUD operations and search functionality.
    """

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self._session = session

    async def create(self, data: ComponentCreateDTO) -> ComponentResponseDTO:
        """Create a new component."""
        component = Component(
            name=data.name,
            namespace=data.namespace,
            description=data.description,
            type=data.type,
            author=data.author,
            license_type=data.license_type,
            homepage=data.homepage,
            repository_url=data.repository_url,
            package_manager=data.package_manager,
            package_reference=data.package_reference,
            properties=data.properties,
        )
        self._session.add(component)
        await self._session.commit()
        await self._session.refresh(component)
        return ComponentResponseDTO.model_validate(component)

    async def get(self, component_id: str) -> ComponentResponseDTO | None:
        """Get a component by ID."""
        stmt = select(Component).where(Component.id == component_id)
        result = await self._session.execute(stmt)
        component = result.scalar_one_or_none()
        if component:
            return ComponentResponseDTO.model_validate(component)
        return None

    async def get_by_full_name(self, namespace: str, name: str) -> ComponentResponseDTO | None:
        """Get a component by namespace and name."""
        namespace = namespace.lower().replace("-", "_").replace(".", "_")
        stmt = select(Component).where(
            Component.namespace == namespace,
            Component.name == name,
        )
        result = await self._session.execute(stmt)
        component = result.scalar_one_or_none()
        if component:
            return ComponentResponseDTO.model_validate(component)
        return None

    async def update(self, component_id: str, updates: dict[str, Any]) -> ComponentResponseDTO | None:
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
        return ComponentResponseDTO.model_validate(component)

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

    async def search(self, request: ComponentSearchRequestDTO) -> tuple[list[ComponentResponseDTO], int]:
        """Search for components with filters."""
        stmt = select(Component)

        # Build filters
        filters = []
        if request.query:
            filters.append(
                or_(
                    Component.name.ilike(f"%{request.query}%"),
                    Component.description.ilike(f"%{request.query}%"),
                    Component.namespace.ilike(f"%{request.query}%"),
                )
            )
        if request.component_type:
            filters.append(Component.type == request.component_type)
        if request.status:
            filters.append(Component.status == request.status)
        if request.namespace:
            filters.append(Component.namespace == request.namespace)
        if request.author:
            filters.append(Component.author == request.author)

        if filters:
            stmt = stmt.where(*filters)

        # Sort
        valid_sort_fields = ["created_at", "updated_at", "name", "type", "status"]
        sort_field = request.sort_by if request.sort_by in valid_sort_fields else "created_at"
        if request.sort_order == "asc":
            stmt = stmt.order_by(getattr(Component, sort_field).asc())
        else:
            stmt = stmt.order_by(getattr(Component, sort_field).desc())

        # Get total count
        count_stmt = select(func.count(Component.id)).where(*filters) if filters else select(func.count(Component.id))
        count_result = await self._session.execute(count_stmt)
        total_count = count_result.scalar_one()

        # Get results with pagination
        stmt = stmt.limit(request.limit).offset(request.offset)
        result = await self._session.execute(stmt)
        components = result.scalars().all()

        dtos = [ComponentResponseDTO.model_validate(c) for c in components]
        return dtos, total_count

    async def list(self, limit: int = 20, offset: int = 0) -> tuple[list[ComponentResponseDTO], int]:
        """List all components with pagination."""
        stmt = select(Component).order_by(Component.created_at.desc()).limit(limit).offset(offset)
        count_stmt = select(func.count(Component.id))

        count_result = await self._session.execute(count_stmt)
        total_count = count_result.scalar_one()

        result = await self._session.execute(stmt)
        components = result.scalars().all()

        dtos = [ComponentResponseDTO.model_validate(c) for c in components]
        return dtos, total_count

    async def update_status(
        self,
        component_id: str,
        status: ComponentStatus,
    ) -> ComponentResponseDTO | None:
        """Update component status."""
        return await self.update(component_id, {"status": status})

    async def add_property(
        self,
        component_id: str,
        key: str,
        value: Any,
    ) -> ComponentResponseDTO | None:
        """Add or update a custom property on a component."""
        stmt = select(Component).where(Component.id == component_id)
        result = await self._session.execute(stmt)
        component = result.scalar_one_or_none()
        if component is None:
            return None

        if component.properties is None:
            component.properties = {}
        component.properties[key] = value

        await self._session.commit()
        await self._session.refresh(component)
        return ComponentResponseDTO.model_validate(component)
