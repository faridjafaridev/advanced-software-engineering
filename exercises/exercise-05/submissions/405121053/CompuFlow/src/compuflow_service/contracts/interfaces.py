"""
Repository and service interfaces for the application layer.
Implements interface-based design from Sommerville Ch. 17 (CBSE).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from datetime import datetime
from typing import Any

from compuflow_service.domain.models import (
    AuditEvent,
    Component,
    ComponentStatus,
    ComponentType,
    ComponentVersion,
    DistributedNode,
    InventoryItem,
)


class IComponentRepository(ABC):
    """Interface for component persistence operations."""

    @abstractmethod
    async def get_by_id(self, component_id: str) -> Component | None:
        """Get a component by its ID."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_namespace_name(self, namespace: str, name: str) -> Component | None:
        """Get a component by namespace and name."""
        raise NotImplementedError

    @abstractmethod
    async def list(
        self,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> Sequence[Component]:
        """List components with pagination."""
        raise NotImplementedError

    @abstractmethod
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
    ) -> Sequence[Component]:
        """Search components with filters."""
        raise NotImplementedError

    @abstractmethod
    async def create(self, component: Component) -> Component:
        """Create a new component."""
        raise NotImplementedError

    @abstractmethod
    async def update(self, component_id: str, updates: dict[str, Any]) -> Component | None:
        """Update a component."""
        raise NotImplementedError

    @abstractmethod
    async def delete(self, component_id: str) -> bool:
        """Delete a component."""
        raise NotImplementedError

    @abstractmethod
    async def count(self) -> int:
        """Get total count of components."""
        raise NotImplementedError


class IComponentVersionRepository(ABC):
    """Interface for component version persistence operations."""

    @abstractmethod
    async def get_by_id(self, version_id: str) -> ComponentVersion | None:
        """Get a version by its ID."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_component_id(self, component_id: str) -> Sequence[ComponentVersion]:
        """Get all versions for a component."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_component_and_version(
        self,
        component_id: str,
        version: str,
    ) -> ComponentVersion | None:
        """Get a specific version of a component."""
        raise NotImplementedError

    @abstractmethod
    async def get_latest_stable(self, component_id: str) -> ComponentVersion | None:
        """Get the latest stable version of a component."""
        raise NotImplementedError

    @abstractmethod
    async def create(self, version: ComponentVersion) -> ComponentVersion:
        """Create a new version."""
        raise NotImplementedError

    @abstractmethod
    async def delete(self, version_id: str) -> bool:
        """Delete a version."""
        raise NotImplementedError

    @abstractmethod
    async def count(self, component_id: str | None = None) -> int:
        """Get count of versions, optionally filtered by component."""
        raise NotImplementedError


class IInventoryRepository(ABC):
    """Interface for inventory persistence operations."""

    @abstractmethod
    async def get_by_id(self, item_id: str) -> InventoryItem | None:
        """Get an inventory item by its ID."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_sku(self, sku: str) -> InventoryItem | None:
        """Get an inventory item by SKU."""
        raise NotImplementedError

    @abstractmethod
    async def list(
        self,
        component_id: str | None = None,
        status: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> Sequence[InventoryItem]:
        """List inventory items with optional filters."""
        raise NotImplementedError

    @abstractmethod
    async def create(self, item: InventoryItem) -> InventoryItem:
        """Create a new inventory item."""
        raise NotImplementedError

    @abstractmethod
    async def update_quantity(self, item_id: str, quantity: int) -> InventoryItem | None:
        """Update the quantity of an inventory item."""
        raise NotImplementedError

    @abstractmethod
    async def update_status(self, item_id: str, status: str) -> InventoryItem | None:
        """Update the status of an inventory item."""
        raise NotImplementedError

    @abstractmethod
    async def delete(self, item_id: str) -> bool:
        """Delete an inventory item."""
        raise NotImplementedError

    @abstractmethod
    async def count(self) -> int:
        """Get total count of inventory items."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_component(self, component_id: str) -> Sequence[InventoryItem]:
        """Get all inventory items for a component."""
        raise NotImplementedError


class INodeRepository(ABC):
    """Interface for distributed node persistence operations."""

    @abstractmethod
    async def get_by_id(self, node_id: str) -> DistributedNode | None:
        """Get a node by its ID."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_external_id(self, external_node_id: str) -> DistributedNode | None:
        """Get a node by its external identifier."""
        raise NotImplementedError

    @abstractmethod
    async def list_active(self, limit: int = 100) -> Sequence[DistributedNode]:
        """List all active nodes."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_lease_status(self, valid_only: bool = True) -> Sequence[DistributedNode]:
        """Get nodes by lease status."""
        raise NotImplementedError

    @abstractmethod
    async def create_or_update(self, node: DistributedNode) -> DistributedNode:
        """Create or update a node (upsert pattern)."""
        raise NotImplementedError

    @abstractmethod
    async def heartbeat(self, node_id: str, heartbeat_data: dict[str, Any]) -> DistributedNode | None:
        """Process a node heartbeat."""
        raise NotImplementedError

    @abstractmethod
    async def update_lease(self, node_id: str, expires_at: datetime | None) -> bool:
        """Update node lease expiration."""
        raise NotImplementedError

    @abstractmethod
    async def deactivate(self, node_id: str) -> bool:
        """Deactivate a node."""
        raise NotImplementedError

    @abstractmethod
    async def sync_nodes(self, node_ids: list[str]) -> int:
        """Sync multiple nodes."""
        raise NotImplementedError

    @abstractmethod
    async def count(self) -> int:
        """Get total count of nodes."""
        raise NotImplementedError


class IAuditService(ABC):
    """Interface for audit event recording and querying."""

    @abstractmethod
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
        raise NotImplementedError

    @abstractmethod
    async def get_by_id(self, event_id: str) -> AuditEvent | None:
        """Get an audit event by ID."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_correlation_id(self, correlation_id: str) -> Sequence[AuditEvent]:
        """Get all events for a correlation ID."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_idempotency_key(self, idempotency_key: str) -> Sequence[AuditEvent]:
        """Get all events for an idempotency key."""
        raise NotImplementedError

    @abstractmethod
    async def list(
        self,
        event_types: list[str] | None = None,
        actor_type: str | None = None,
        resource_type: str | None = None,
        limit: int = 100,
        offset: int = 0,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> Sequence[AuditEvent]:
        """List audit events with filters."""
        raise NotImplementedError

    @abstractmethod
    async def export(
        self,
        start_date: datetime,
        end_date: datetime,
        event_types: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Export audit events for external systems."""
        raise NotImplementedError


class ICompatibilityChecker(ABC):
    """Interface for component compatibility checking."""

    @abstractmethod
    async def check_compatibility(
        self,
        component_ids: list[str],
        component_versions: dict[str, str] | None = None,
    ) -> dict[str, dict[str, bool]]:
        """
        Check compatibility between components.

        Returns a matrix of component compatibility.
        """
        raise NotImplementedError

    @abstractmethod
    async def validate_compatibility_chain(
        self,
        component_ids: list[str],
    ) -> tuple[bool, str | None]:
        """
        Validate that a chain of components are all mutually compatible.

        Returns (is_valid, reason_if_invalid).
        """
        raise NotImplementedError

    @abstractmethod
    async def get_compatibility_reason(
        self,
        component_id_a: str,
        component_id_b: str,
    ) -> str | None:
        """Get the reason for incompatibility between two components."""
        raise NotImplementedError

    @abstractmethod
    async def suggest_fixes(
        self,
        incompatible_pairs: list[tuple[str, str]],
    ) -> dict[str, str | None]:
        """Suggest fixes for incompatible component pairs."""
        raise NotImplementedError
