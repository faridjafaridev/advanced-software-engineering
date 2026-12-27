"""
Domain models for CompuFlow Service.
Implements entity patterns from Sommerville Ch. 16 (Software Reuse).
"""

import enum
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    UniqueConstraint,
    Index,
    JSON,
)
from sqlalchemy.dialects.sqlite import JSON as SQLiteJSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from compuflow_service.database import Base


# Association table for component compatibility (many-to-many self-reference)
component_compatibility = Table(
    "component_compatibility",
    Base.metadata,
    Column("component_id", String(36), ForeignKey("components.id"), primary_key=True),
    Column("compatible_component_id", String(36), ForeignKey("components.id"), primary_key=True),
    Column("min_version", String(32)),
    Column("max_version", String(32)),
    Column("is_compatible", Boolean, default=True),
    Column("reason", Text, nullable=True),
    UniqueConstraint(
        "component_id", "compatible_component_id",
        name="uq_component_compatibility_pair"
    ),
    Index("ix_compatibility_source", "component_id"),
    Index("ix_compatibility_target", "compatible_component_id"),
)


class ComponentType(enum.Enum):
    """Enumeration of component types for categorization."""
    SOFTWARE_LIBRARY = "SOFTWARE_LIBRARY"
    SOFTWARE_FRAMEWORK = "SOFTWARE_FRAMEWORK"
    SOFTWARE_MIDDLEWARE = "SOFTWARE_MIDDLEWARE"
    HARDWARE_CHIP = "HARDWARE_CHIP"
    HARDWARE_MODULE = "HARDWARE_MODULE"
    HARDWARE_DEVICE = "HARDWARE_DEVICE"
    INTERFACE = "INTERFACE"
    PROTOCOL = "PROTOCOL"


class ComponentStatus(enum.Enum):
    """Enumeration of component availability status."""
    ACTIVE = "ACTIVE"
    DEPRECATED = "DEPRECATED"
    OBSOLETE = "OBSOLETE"
    EXPERIMENTAL = "EXPERIMENTAL"


class Component(Base):
    """
    Component entity representing a reusable software or hardware component.

    This is the core aggregate root for the component registry.
    Implements entity pattern with version lifecycle from Ch. 17 (CBSE).
    """

    __tablename__ = "components"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # Basic identification
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    namespace: Mapped[str] = mapped_column(String(100), nullable=False, default="default")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Categorization
    type: Mapped[ComponentType] = mapped_column(Enum(ComponentType), nullable=False)
    status: Mapped[ComponentStatus] = mapped_column(Enum(ComponentStatus), nullable=False, default=ComponentStatus.ACTIVE)

    # Metadata
    author: Mapped[str | None] = mapped_column(String(255), nullable=True)
    license_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    homepage: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Version information
    latest_version: Mapped[str | None] = mapped_column(String(32), nullable=True)

    # Repository information
    repository_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    package_manager: Mapped[str | None] = mapped_column(String(50), nullable=True)
    package_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Custom properties (for extensibility)
    properties: Mapped[dict[str, Any]] = mapped_column(SQLiteJSON, nullable=True, default=dict)

    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    versions: Mapped[list["ComponentVersion"]] = relationship(
        "ComponentVersion",
        back_populates="component",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    composes: Mapped[list["Component"]] = relationship(
        "Component",
        secondary=component_compatibility,
        primaryjoin=id == component_compatibility.c.component_id,
        secondaryjoin=id == component_compatibility.c.compatible_component_id,
        backref="composed_by",
        lazy="selectin",
    )

    __table_args__ = (
        UniqueConstraint("namespace", "name", name="uq_component_namespace_name"),
        Index("ix_component_name", "name"),
        Index("ix_component_type", "type"),
        Index("ix_component_status", "status"),
    )

    def __repr__(self) -> str:
        return f"Component(id={self.id!r}, name={self.name!r}, namespace={self.namespace!r})"


class ComponentVersion(Base):
    """
    ComponentVersion entity representing a specific version of a component.

    Implements semantic versioning and version metadata.
    """

    __tablename__ = "component_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    component_id: Mapped[str] = mapped_column(String(36), ForeignKey("components.id"), nullable=False)

    version: Mapped[str] = mapped_column(String(32), nullable=False)
    release_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Version metadata
    is_prerelease: Mapped[bool] = mapped_column(Boolean, default=False)
    is_stable: Mapped[bool] = mapped_column(Boolean, default=True)
    major: Mapped[int] = mapped_column(Integer, default=0)
    minor: Mapped[int] = mapped_column(Integer, default=0)
    patch: Mapped[int] = mapped_column(Integer, default=0)

    # Size and performance metrics
    size_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    lines_of_code: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Compatibility information
    python_version: Mapped[str | None] = mapped_column(String(20), nullable=True)
    compatible_architectures: Mapped[list[str] | None] = mapped_column(SQLiteJSON, nullable=True, default=None)

    # Download/usage metrics
    download_count: Mapped[int] = mapped_column(Integer, default=0)
    star_count: Mapped[int] = mapped_column(Integer, default=0)

    # Changelog and release notes
    changelog: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    created_by: Mapped[str | None] = mapped_column(String(255), nullable=True)

    component: Mapped[Component] = relationship("Component", back_populates="versions")

    __table_args__ = (
        UniqueConstraint("component_id", "version", name="uq_component_version"),
        Index("ix_component_version_component_id", "component_id"),
        Index("ix_component_version_version", "version"),
    )

    @property
    def is_latest(self) -> bool:
        """Check if this is the latest stable version."""
        return self.is_stable and not self.is_prerelease

    def to_semver(self) -> str:
        """Return semantic version string."""
        return f"{self.major}.{self.minor}.{self.patch}"


class InventoryItem(Base):
    """
    InventoryItem entity representing an item in the component inventory.

    Tracks component instances in a distributed inventory system.
    """

    __tablename__ = "inventory_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    component_id: Mapped[str] = mapped_column(String(36), ForeignKey("components.id"), nullable=False)
    component_version_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("component_versions.id"),
        nullable=True
    )

    # Inventory tracking
    sku: Mapped[str | None] = mapped_column(String(100), nullable=True, unique=True)
    quantity: Mapped[int] = mapped_column(Integer, default=0)

    @property
    def is_in_stock(self) -> bool:
        return self.quantity > 0
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Physical/digital characteristics
    status: Mapped[str] = mapped_column(String(50), default="available")

    # Metadata
    acquired_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_stocked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Custom properties
    # Custom properties
    extra_data: Mapped[dict[str, Any]] = mapped_column("metadata", SQLiteJSON, nullable=True, default=dict)
    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    component: Mapped[Component] = relationship("Component")
    version: Mapped[ComponentVersion | None] = relationship("ComponentVersion")

    __table_args__ = (
        Index("ix_inventory_component_id", "component_id"),
        Index("ix_inventory_sku", "sku"),
        Index("ix_inventory_status", "status"),
    )


class DistributedNode(Base):
    """
    DistributedNode entity representing a node in the distributed inventory system.

    Implements node lease and sync tracking from Sommerville Ch. 18 (Distributed Systems).
    """

    __tablename__ = "distributed_nodes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # Node identification
    node_id: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    node_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    node_type: Mapped[str] = mapped_column(String(50), default="replica")

    # Network information
    host: Mapped[str] = mapped_column(String(255), nullable=True)
    port: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Lease and status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    lease_expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    @property
    def is_lease_valid(self) -> bool:
        return self.lease_expires_at is None or self.lease_expires_at > datetime.utcnow()
    last_heartbeat: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Sync configuration
    sync_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    sync_interval_seconds: Mapped[int] = mapped_column(Integer, default=60)
    last_sync_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Node capabilities
    capabilities: Mapped[dict[str, Any]] = mapped_column(SQLiteJSON, nullable=True, default=dict)

    # Load information
    load_factor: Mapped[float] = mapped_column(Float, default=0.0)

    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index("ix_node_node_id", "node_id"),
        Index("ix_node_is_active", "is_active"),
        Index("ix_node_lease_expires", "lease_expires_at"),
    )


class AuditEvent(Base):
    """
    AuditEvent entity for tracking all system operations.

    Implements audit trail pattern for compliance and debugging.
    """

    __tablename__ = "audit_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # Event identification
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    correlation_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    idempotency_key: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)

    # Actor information
    actor_type: Mapped[str] = mapped_column(String(50), default="system")
    actor_id: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Resource information
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False)
    resource_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)

    # Event details
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    payload: Mapped[dict[str, Any]] = mapped_column(SQLiteJSON, nullable=True, default=dict)
        # Custom properties
    extra_data: Mapped[dict[str, Any]] = mapped_column("metadata", SQLiteJSON, nullable=True, default=dict)

    # Status
    status: Mapped[str] = mapped_column(String(20), default="success")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Network context
    source_ip: Mapped[str | None] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Timestamp
    occurred_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    __table_args__ = (
        Index("ix_audit_event_type", "event_type"),
        Index("ix_audit_event_correlation", "correlation_id"),
        Index("ix_audit_event_resource", "resource_type", "resource_id"),
        Index("ix_audit_event_occurred", "occurred_at"),
    )

    def __repr__(self) -> str:
        return f"AuditEvent(id={self.id!r}, event_type={self.event_type!r}, action={self.action!r})"
