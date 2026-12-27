"""
Audit event repository implementation.
Implements audit trail with efficient querying and export capabilities.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import select, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from compuflow_service.contracts.interfaces import IAuditService
from compuflow_service.domain.models import AuditEvent


class AuditRepository:
    """Repository for audit event persistence and querying."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self._session = session

    async def create(self, event: AuditEvent) -> AuditEvent:
        """Persist an audit event."""
        self._session.add(event)
        await self._session.commit()
        await self._session.refresh(event)
        return event

    async def get_by_id(self, event_id: str) -> AuditEvent | None:
        """Retrieve an audit event by ID."""
        stmt = select(AuditEvent).where(AuditEvent.id == event_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_correlation_id(self, correlation_id: str) -> list[AuditEvent]:
        """Get all events for a correlation ID."""
        stmt = select(AuditEvent).where(
            AuditEvent.correlation_id == correlation_id
        ).order_by(AuditEvent.occurred_at.desc())
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_idempotency_key(self, idempotency_key: str) -> list[AuditEvent]:
        """Get all events for an idempotency key."""
        stmt = select(AuditEvent).where(
            AuditEvent.idempotency_key == idempotency_key
        ).order_by(AuditEvent.occurred_at.desc())
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def list(
        self,
        event_types: list[str] | None = None,
        actor_type: str | None = None,
        resource_type: str | None = None,
        limit: int = 100,
        offset: int = 0,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[AuditEvent]:
        """List audit events with filters."""
        stmt = select(AuditEvent)

        filters = []
        if event_types:
            filters.append(AuditEvent.event_type.in_(event_types))
        if actor_type:
            filters.append(AuditEvent.actor_type == actor_type)
        if resource_type:
            filters.append(AuditEvent.resource_type == resource_type)
        if start_date:
            filters.append(AuditEvent.occurred_at >= start_date)
        if end_date:
            filters.append(AuditEvent.occurred_at <= end_date)

        if filters:
            stmt = stmt.where(and_(*filters))

        stmt = stmt.order_by(desc(AuditEvent.occurred_at)).limit(limit).offset(offset)

        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def export(
        self,
        start_date: datetime,
        end_date: datetime,
        event_types: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Export audit events for external systems."""
        stmt = select(AuditEvent).where(
            and_(
                AuditEvent.occurred_at >= start_date,
                AuditEvent.occurred_at <= end_date,
            )
        )

        if event_types:
            stmt = stmt.where(AuditEvent.event_type.in_(event_types))

        stmt = stmt.order_by(AuditEvent.occurred_at.asc())

        result = await self._session.execute(stmt)
        events = result.scalars().all()

        # Convert to dictionaries for export
        return [
            {
                "id": event.id,
                "event_type": event.event_type,
                "correlation_id": event.correlation_id,
                "idempotency_key": event.idempotency_key,
                "actor_type": event.actor_type,
                "actor_id": event.actor_id,
                "resource_type": event.resource_type,
                "resource_id": event.resource_id,
                "action": event.action,
                "description": event.description,
                "payload": event.payload,
                "metadata": event.metadata,
                "status": event.status,
                "error_message": event.error_message,
                "source_ip": event.source_ip,
                "user_agent": event.user_agent,
                "occurred_at": event.occurred_at.isoformat() if event.occurred_at else None,
            }
            for event in events
        ]
