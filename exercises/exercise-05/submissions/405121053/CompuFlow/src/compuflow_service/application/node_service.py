"""
Node service for managing distributed nodes and their leases.
Implements distributed systems patterns from Sommerville Ch. 18.
"""

from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from compuflow_service.contracts.dtos import (
    NodeHeartbeatDTO,
    NodeStatusDTO,
)
from compuflow_service.domain.models import DistributedNode
from compuflow_service.config import Settings, get_settings


class NodeService:
    """
    Service for distributed node management.

    Handles node registration, heartbeat, lease management, and sync coordination.
    """

    def __init__(self, session: AsyncSession, settings: Settings | None = None):
        """Initialize with database session and settings."""
        self._session = session
        if settings is None:
            settings = get_settings()
        self._settings = settings

    async def register_node(self, data: NodeHeartbeatDTO) -> NodeStatusDTO:
        """Register or update a node."""
        now = datetime.utcnow()
        lease_expires = now + timedelta(seconds=self._settings.node_lease_duration_seconds)

        stmt = select(DistributedNode).where(DistributedNode.node_id == data.node_id)
        result = await self._session.execute(stmt)
        node = result.scalar_one_or_none()

        if node is None:
            # Create new node
            node = DistributedNode(
                node_id=data.node_id,
                node_name=data.node_name,
                node_type=data.node_type,
                host=data.host,
                port=data.port,
                is_active=data.is_active,
                sync_enabled=data.sync_enabled,
                sync_interval_seconds=data.sync_interval_seconds,
                capabilities=data.capabilities,
                lease_expires_at=lease_expires,
                last_heartbeat=now,
            )
            self._session.add(node)
        else:
            # Update existing node
            node.node_name = data.node_name
            node.node_type = data.node_type
            node.host = data.host
            node.port = data.port
            node.is_active = data.is_active
            node.sync_enabled = data.sync_enabled
            node.sync_interval_seconds = data.sync_interval_seconds
            node.capabilities = data.capabilities
            node.lease_expires_at = lease_expires
            node.last_heartbeat = now
            node.updated_at = now

        await self._session.commit()
        await self._session.refresh(node)
        return self._to_dto(node)

    async def heartbeat(self, node_id: str) -> NodeStatusDTO | None:
        """Process a node heartbeat and extend lease."""
        stmt = select(DistributedNode).where(DistributedNode.node_id == node_id)
        result = await self._session.execute(stmt)
        node = result.scalar_one_or_none()

        if node is None or not node.is_active:
            return None

        now = datetime.utcnow()
        lease_expires = now + timedelta(seconds=self._settings.node_lease_duration_seconds)

        node.last_heartbeat = now
        node.lease_expires_at = lease_expires
        node.load_factor = 0.0  # Reset load factor on heartbeat

        await self._session.commit()
        await self._session.refresh(node)
        return self._to_dto(node)

    async def get_node(self, node_id: str) -> NodeStatusDTO | None:
        """Get a node by ID."""
        stmt = select(DistributedNode).where(DistributedNode.node_id == node_id)
        result = await self._session.execute(stmt)
        node = result.scalar_one_or_none()
        if node:
            return self._to_dto(node)
        return None

    async def get_node_by_db_id(self, node_db_id: str) -> NodeStatusDTO | None:
        """Get a node by database ID."""
        stmt = select(DistributedNode).where(DistributedNode.id == node_db_id)
        result = await self._session.execute(stmt)
        node = result.scalar_one_or_none()
        if node:
            return self._to_dto(node)
        return None

    async def list_active_nodes(self, limit: int = 100) -> list[NodeStatusDTO]:
        """List all active nodes with valid leases."""
        now = datetime.utcnow()
        stmt = select(DistributedNode).where(
            and_(
                DistributedNode.is_active == True,
                or_(
                    DistributedNode.lease_expires_at > now,
                    DistributedNode.lease_expires_at == None,
                ),
            ),
        ).order_by(DistributedNode.last_heartbeat.desc()).limit(limit)

        result = await self._session.execute(stmt)
        nodes = result.scalars().all()
        return [self._to_dto(n) for n in nodes]

    async def deactivate_node(self, node_id: str, reason: str | None = None) -> bool:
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

    async def update_node_load(self, node_id: str, load_factor: float) -> NodeStatusDTO | None:
        """Update node load factor for load balancing."""
        stmt = select(DistributedNode).where(DistributedNode.node_id == node_id)
        result = await self._session.execute(stmt)
        node = result.scalar_one_or_none()
        if node is None:
            return None

        node.load_factor = max(0.0, min(1.0, load_factor))
        await self._session.commit()
        await self._session.refresh(node)
        return self._to_dto(node)

    async def sync_nodes(self, node_ids: list[str]) -> int:
        """Sync multiple nodes - increment their sync timestamps."""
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

    async def get_node_status(self) -> dict[str, Any]:
        """Get overall cluster status."""
        now = datetime.utcnow()

        stmt = select(DistributedNode)
        result = await self._session.execute(stmt)
        nodes = result.scalars().all()

        total = len(nodes)
        active = sum(1 for n in nodes if n.is_active)
        leased = sum(1 for n in nodes if n.lease_expires_at and n.lease_expires_at > now)
        syncing = sum(1 for n in nodes if n.last_sync_at and (now - n.last_sync_at).total_seconds() < 300)

        avg_load = sum(n.load_factor for n in nodes) / total if total > 0 else 0.0

        return {
            "total_nodes": total,
            "active_nodes": active,
            "leased_nodes": leased,
            "recently_synced": syncing,
            "average_load_factor": avg_load,
            "timestamp": now.isoformat(),
        }

    def _to_dto(self, node: DistributedNode) -> NodeStatusDTO:
        """Convert node entity to DTO."""
        return NodeStatusDTO(
            id=node.id,
            node_id=node.node_id,
            node_name=node.node_name,
            node_type=node.node_type,
            host=node.host,
            port=node.port,
            is_active=node.is_active,
            lease_expires_at=node.lease_expires_at,
            last_heartbeat=node.last_heartbeat,
            sync_enabled=node.sync_enabled,
            last_sync_at=node.last_sync_at,
            load_factor=node.load_factor,
            capabilities=node.capabilities or {},
            created_at=node.created_at,
            updated_at=node.updated_at,
        )
