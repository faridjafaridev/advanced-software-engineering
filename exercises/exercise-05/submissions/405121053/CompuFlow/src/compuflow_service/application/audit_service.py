"""
Audit service for recording and querying audit events.
Implements audit trail pattern for compliance and debugging.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from compuflow_service.contracts.interfaces import IAuditService
from compuflow_service.domain.models import AuditEvent
from compuflow_service.infrastructure.repositories.audit_repository import AuditRepository


class AuditService(IAuditService):
    """
    Service for recording and querying audit events.

    Implements the application service pattern with dependency injection.
    """

    def __init__(self, session: AsyncSession | None = None, repo: AuditRepository | None = None):
        """Initialize with session or repository."""
        if session is not None and repo is None:
            self._repo = AuditRepository(session)
        elif repo is not None:
            self._repo = repo
        else:
            raise ValueError("Either session or repo must be provided")

    async def record(
        self,
        event_type: str,
        action: str,
        resource_type: str,
        resource_id: str | None = None,
        actor_type: str = "system",
        actor_id: str | None = None,
        correlation_id: str | None = None,
        idempotency_key: str | None = None,
        description: str | None = None,
        payload: dict[str, Any] | None = None,
        metadata: dict[str, Any] | None = None,
        status: str = "success",
        error_message: str | None = None,
        source_ip: str | None = None,
        user_agent: str | None = None,
    ) -> AuditEvent:
        """Record an audit event."""
        event = AuditEvent(
            event_type=event_type,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            actor_type=actor_type,
            actor_id=actor_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            description=description,
            payload=payload or {},
            extra_data=metadata or {},
            status=status,
            error_message=error_message,
            source_ip=source_ip,
            user_agent=user_agent,
        )
        return await self._repo.create(event)

    async def get_by_id(self, event_id: str) -> AuditEvent | None:
        """Get an audit event by ID."""
        return await self._repo.get_by_id(event_id)

    async def get_by_correlation_id(self, correlation_id: str) -> list[AuditEvent]:
        """Get all events for a correlation ID."""
        return await self._repo.get_by_correlation_id(correlation_id)

    async def get_by_idempotency_key(self, idempotency_key: str) -> list[AuditEvent]:
        """Get all events for an idempotency key."""
        return await self._repo.get_by_idempotency_key(idempotency_key)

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
        return await self._repo.list(
            event_types=event_types,
            actor_type=actor_type,
            resource_type=resource_type,
            limit=limit,
            offset=offset,
            start_date=start_date,
            end_date=end_date,
        )

    async def export(
        self,
        start_date: datetime,
        end_date: datetime,
        event_types: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Export audit events for external systems."""
        return await self._repo.export(start_date, end_date, event_types)
