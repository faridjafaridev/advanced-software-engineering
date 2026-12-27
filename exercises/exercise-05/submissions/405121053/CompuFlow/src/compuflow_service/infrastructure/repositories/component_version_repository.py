"""
Component version repository implementation.
Implements version management with semantic versioning support.
"""

from typing import Any

from sqlalchemy import select, and_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from compuflow_service.contracts.interfaces import IComponentVersionRepository
from compuflow_service.domain.models import ComponentVersion


class ComponentVersionRepository(IComponentVersionRepository):
    """Repository for component version persistence."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self._session = session

    async def get_by_id(self, version_id: str) -> ComponentVersion | None:
        """Get a version by its ID."""
        stmt = select(ComponentVersion).where(ComponentVersion.id == version_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_component_id(self, component_id: str) -> list[ComponentVersion]:
        """Get all versions for a component."""
        stmt = (
            select(ComponentVersion)
            .where(ComponentVersion.component_id == component_id)
            .order_by(
                desc(ComponentVersion.is_stable),
                desc(ComponentVersion.major),
                desc(ComponentVersion.minor),
                desc(ComponentVersion.patch),
            )
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_component_and_version(
        self,
        component_id: str,
        version: str,
    ) -> ComponentVersion | None:
        """Get a specific version of a component."""
        stmt = select(ComponentVersion).where(
            and_(ComponentVersion.component_id == component_id, ComponentVersion.version == version)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_latest_stable(self, component_id: str) -> ComponentVersion | None:
        """Get the latest stable version of a component."""
        stmt = (
            select(ComponentVersion)
            .where(
                and_(
                    ComponentVersion.component_id == component_id,
                    ComponentVersion.is_stable == True,
                    ComponentVersion.is_prerelease == False,
                )
            )
            .order_by(
                desc(ComponentVersion.major),
                desc(ComponentVersion.minor),
                desc(ComponentVersion.patch),
            )
            .limit(1)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, version: ComponentVersion) -> ComponentVersion:
        """Create a new version."""
        self._session.add(version)
        await self._session.commit()
        await self._session.refresh(version)
        return version

    async def delete(self, version_id: str) -> bool:
        """Delete a version."""
        stmt = select(ComponentVersion).where(ComponentVersion.id == version_id)
        result = await self._session.execute(stmt)
        version = result.scalar_one_or_none()
        if version is None:
            return False

        await self._session.delete(version)
        await self._session.commit()
        return True

    async def count(self, component_id: str | None = None) -> int:
        """Get count of versions, optionally filtered by component."""
        stmt = select(func.count(ComponentVersion.id))
        if component_id:
            stmt = stmt.where(ComponentVersion.component_id == component_id)
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def get_prereleases(self, component_id: str) -> list[ComponentVersion]:
        """Get all prerelease versions for a component."""
        stmt = (
            select(ComponentVersion)
            .where(
                and_(
                    ComponentVersion.component_id == component_id,
                    ComponentVersion.is_prerelease == True,
                )
            )
            .order_by(desc(ComponentVersion.created_at))
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_semver_range(
        self,
        component_id: str,
        min_version: str | None = None,
        max_version: str | None = None,
        stable_only: bool = True,
    ) -> list[ComponentVersion]:
        """Get versions within a semantic version range."""
        stmt = select(ComponentVersion).where(ComponentVersion.component_id == component_id)

        filters = []
        if stable_only:
            filters.append(ComponentVersion.is_stable == True)

        if filters:
            stmt = stmt.where(and_(*filters))

        stmt = stmt.order_by(
            desc(ComponentVersion.major),
            desc(ComponentVersion.minor),
            desc(ComponentVersion.patch),
        )

        result = await self._session.execute(stmt)
        versions = list(result.scalars().all())

        # Filter by version range (simple numeric comparison)
        if min_version:
            min_parts = min_version.split(".")[:3]
            versions = [
                v for v in versions
                if (v.major, v.minor, v.patch) >= (
                    int(min_parts[0]) if len(min_parts) > 0 else 0,
                    int(min_parts[1]) if len(min_parts) > 1 else 0,
                    int(min_parts[2]) if len(min_parts) > 2 else 0,
                )
            ]

        if max_version:
            max_parts = max_version.split(".")[:3]
            versions = [
                v for v in versions
                if (v.major, v.minor, v.patch) <= (
                    int(max_parts[0]) if len(max_parts) > 0 else 0,
                    int(max_parts[1]) if len(max_parts) > 1 else 0,
                    int(max_parts[2]) if len(max_parts) > 2 else 0,
                )
            ]

        return versions
