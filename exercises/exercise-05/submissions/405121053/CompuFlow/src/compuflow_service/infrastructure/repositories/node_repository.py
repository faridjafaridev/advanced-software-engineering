"""
Node repository implementation.
Implements distributed node persistence with lease management.
"""

from datetime import datetime
from typing import Any

from sqlalchemy import select, and_, or_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from compuflow_service.contracts.interfaces import INodeRepository
from compuflow_service.domain.models import DistributedNode


class NodeRepository(INodeRepository):
    """Repository for distributed node persistence."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self._session = session

    async def get_by_id(self, node_id: str) -> DistributedNode | None:
        """Get a node by its database ID."""
        stmt = select(DistributedNode).where(DistributedNode.id == node_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_external_id(self, external_node_id: str) -> DistributedNode | None:
        """Get a node by its external identifier."""
        stmt = select(DistributedNode).where(DistributedNode.node_id == external_node_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(self, limit: int = 100) -> list[DistributedNode]:
        """List all active nodes with valid leases."""
        now = datetime.utcnow()
        stmt = (
            select(DistributedNode)
            .where(
                and_(
                    DistributedNode.is_active == True,
                    or_(
                        DistributedNode.lease_expires_at > now,
                        DistributedNode.lease_expires_at == None,
                    ),
                )
            )
            .order_by(desc(DistributedNode.last_heartbeat))
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_lease_status(self, valid_only: bool = True) -> list[DistributedNode]:
        """Get nodes by lease status."""
        now = datetime.utcnow()
        stmt = select(DistributedNode)

        if valid_only:
            stmt = stmt.where(
                or_(
                    DistributedNode.lease_expires_at > now,
                    DistributedNode.lease_expires_at == None,
                )
            )
        else:
            stmt = stmt.where(
                DistributedNode.lease_expires_at <= now
            )

        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def create_or_update(self, node: DistributedNode) -> DistributedNode:
        """Create or update a node (upsert pattern)."""
        stmt = select(DistributedNode).where(DistributedNode.id == node.id)
        result = await self._session.execute(stmt)
        existing = result.scalar_one_or_none()

        if existing is None:
            self._session.add(node)
            await self._session.commit()
            await self._session.refresh(node)
            return node

        # Update existing node
        node.updated_at = datetime.utcnow()
        for attr in [
            "node_name", "node_type", "host", "port", "is_active",
            "sync_enabled", "sync_interval_seconds", "capabilities",
            "load_factor"
        ]:
            if hasattr(node, attr):
                setattr(existing, attr, getattr(node, attr))

        await self._session.commit()
        await self._session.refresh(existing)
        return existing

    async def heartbeat(self, node_id: str, heartbeat_data: dict[str, Any]) -> DistributedNode | None:
        """Process a node heartbeat."""
        stmt = select(DistributedNode).where(DistributedNode.node_id == node_id)
        result = await self._session.execute(stmt)
        node = result.scalar_one_or_none()
        if node is None:
            return None

        # Update heartbeat info
        node.last_heartbeat = datetime.utcnow()
        if "load_factor" in heartbeat_data:
            node.load_factor = heartbeat_data["load_factor"]
        if "capabilities" in heartbeat_data:
            node.capabilities = heartbeat_data["capabilities"]
        if "is_active" in heartbeat_data:
            node.is_active = heartbeat_data["is_active"]
        if "sync_enabled" in heartbeat_data:
            node.sync_enabled = heartbeat_data["sync_enabled"]

        node.updated_at = datetime.utcnow()
        await self._session.commit()
        await self._session.refresh(node)
        return node

    async def update_lease(self, node_id: str, expires_at: datetime | None) -> bool:
        """Update node lease expiration."""
        stmt = select(DistributedNode).where(DistributedNode.node_id == node_id)
        result = await self._session.execute(stmt)
        node = result.scalar_one_or_none()
        if node is None:
            return False

        node.lease_expires_at = expires_at
        await self._session.commit()
        return True

    async def deactivate(self, node_id: str) -> bool:
        """Deactivate a node."""
        stmt = select(DistributedNode).where(DistributedNode.node_id == node_id)
        result = await self._session.execute(stmt)
        node = result.scalar_one_or_none()
        if node is None:
            return False

        node.is_active = False
        node.updated_at = datetime.utcnow()
        await self._session.commit()
        return True

    async def sync_nodes(self, node_ids: list[str]) -> int:
        """Sync multiple nodes - update their sync timestamps."""
        count = 0
        for node_id in node_ids:
            stmt = select(DistributedNode).where(DistributedNode.node_id == node_id)
            result = await self._session.execute(stmt)
            node = result.scalar_one_or_none()
            if node and node.sync_enabled:
                node.last_sync_at = datetime.utcnow()
                count += 1

        if count > 0:
            await self._session.commit()
        return count

    async def count(self) -> int:
        """Get total count of nodes."""
        stmt = select(func.count(DistributedNode.id))
        result = await self._session.execute(stmt)
        return result.scalar_one()
