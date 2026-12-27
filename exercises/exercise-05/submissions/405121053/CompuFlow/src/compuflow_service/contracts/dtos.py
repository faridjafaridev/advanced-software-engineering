"""
Data Transfer Objects (DTOs) for API contracts.
Implements boundary protection and data validation patterns.
"""

from datetime import datetime
from typing import Any

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator

from compuflow_service.domain.models import ComponentStatus, ComponentType


class ComponentCreateDTO(BaseModel):
    """DTO for creating a new component."""

    model_config = ConfigDict(from_attributes=True)

    name: str = Field(..., min_length=1, max_length=255, description="Component name")
    namespace: str = Field(default="default", max_length=100, description="Component namespace")
    description: str | None = Field(None, max_length=10000, description="Component description")
    type: ComponentType = Field(..., description="Component type")
    author: str | None = Field(None, max_length=255, description="Component author")
    license_type: str | None = Field(None, max_length=100, description="License type")
    homepage: str | None = Field(None, max_length=500, description="Homepage URL")
    repository_url: str | None = Field(None, max_length=500, description="Repository URL")
    package_manager: str | None = Field(None, max_length=50, description="Package manager")
    package_reference: str | None = Field(None, max_length=255, description="Package reference")
    properties: dict[str, Any] = Field(default_factory=dict, description="Custom properties")

    @field_validator("namespace")
    @classmethod
    def validate_namespace(cls, v: str) -> str:
        """Normalize namespace to lowercase with underscores."""
        return v.lower().replace("-", "_").replace(".", "_")


class ComponentResponseDTO(BaseModel):
    """DTO for component response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    namespace: str
    description: str | None
    type: ComponentType
    status: ComponentStatus
    author: str | None
    license_type: str | None
    homepage: str | None
    repository_url: str | None
    package_manager: str | None
    package_reference: str | None
    properties: dict[str, Any]
    latest_version: str | None
    created_at: datetime
    updated_at: datetime

    @property
    def full_name(self) -> str:
        """Return the full component name with namespace."""
        return f"{self.namespace}/{self.name}"


class ComponentSearchRequestDTO(BaseModel):
    """DTO for searching components."""

    model_config = ConfigDict(from_attributes=True)

    query: str | None = Field(None, description="Search query")
    component_type: ComponentType | None = Field(None, description="Filter by type")
    status: ComponentStatus | None = Field(None, description="Filter by status")
    namespace: str | None = Field(None, description="Filter by namespace")
    author: str | None = Field(None, description="Filter by author")
    limit: int = Field(default=20, ge=1, le=100, description="Result limit")
    offset: int = Field(default=0, ge=0, description="Result offset")
    sort_by: str = Field(default="created_at", description="Sort field")
    sort_order: str = Field(default="desc", description="Sort order (asc/desc)")


class ComponentVersionCreateDTO(BaseModel):
    """DTO for creating a new component version."""

    model_config = ConfigDict(from_attributes=True)

    component_id: str = Field(..., description="Component ID")
    version: str = Field(..., min_length=1, max_length=32, description="Semantic version")
    release_date: datetime | None = Field(None, description="Release date")
    is_prerelease: bool = Field(default=False, description="Is prerelease version")
    is_stable: bool = Field(default=True, description="Is stable version")
    major: int = Field(default=0, ge=0, description="Major version")
    minor: int = Field(default=0, ge=0, description="Minor version")
    patch: int = Field(default=0, ge=0, description="Patch version")
    size_bytes: int | None = Field(None, ge=0, description="Size in bytes")
    lines_of_code: int | None = Field(None, ge=0, description="Lines of code")
    python_version: str | None = Field(None, max_length=20, description="Python version compatibility")
    compatible_architectures: list[str] = Field(default_factory=list, description="Compatible architectures")
    changelog: str | None = Field(None, max_length=50000, description="Changelog")
    created_by: str | None = Field(None, max_length=255, description="Created by user")

    @field_validator("version")
    @classmethod
    def validate_semver(cls, v: str) -> str:
        """Validate semantic version format."""
        import re
        if not re.match(r"^\d+\.\d+\.\d+(-[a-zA-Z0-9.]+)?(\+[a-zA-Z0-9.]+)?$", v):
            raise ValueError("Invalid semantic version format")
        return v


class ComponentVersionResponseDTO(BaseModel):
    """DTO for component version response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    component_id: str
    version: str
    release_date: datetime | None
    is_prerelease: bool
    is_stable: bool
    major: int
    minor: int
    patch: int
    size_bytes: int | None
    lines_of_code: int | None
    python_version: str | None
    compatible_architectures: list[str]
    download_count: int
    star_count: int
    changelog: str | None
    created_at: datetime
    created_by: str | None

    def to_semver(self) -> str:
        """Return semantic version string."""
        return f"{self.major}.{self.minor}.{self.patch}"


class CompatibilityCheckRequestDTO(BaseModel):
    """DTO for compatibility check request."""

    model_config = ConfigDict(from_attributes=True)

    component_ids: list[str] = Field(..., min_length=2, description="List of component IDs to check")
    component_versions: dict[str, str] | None = Field(
        default=None,
        description="Optional version constraints per component"
    )
    strict_mode: bool = Field(default=False, description="Fail on any potential incompatibility")


class CompatibilityReportDTO(BaseModel):
    """DTO for compatibility report response."""

    model_config = ConfigDict(from_attributes=True)

    is_compatible: bool
    checked_at: datetime
    component_count: int
    compatible_pairs: list[dict[str, str]]
    incompatible_pairs: list[dict[str, str | None]]
    warnings: list[dict[str, str]]
    reasons: dict[str, str]


class InventoryItemCreateDTO(BaseModel):
    """DTO for creating an inventory item."""

    model_config = ConfigDict(from_attributes=True)

    component_id: str = Field(..., description="Component ID")
    component_version_id: str | None = Field(None, description="Optional version ID")
    sku: str | None = Field(None, max_length=100, description="Stock keeping unit")
    quantity: int = Field(default=0, ge=0, description="Quantity")
    location: str | None = Field(None, max_length=255, description="Storage location")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Item metadata")


class InventoryItemResponseDTO(BaseModel):
    """DTO for inventory item response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    component_id: str
    component_version_id: str | None
    sku: str | None
    quantity: int
    location: str | None
    status: str
    acquired_at: datetime | None
    last_stocked_at: datetime | None
    metadata: dict[str, Any] = Field(validation_alias=AliasChoices("extra_data", "metadata"))
    created_at: datetime
    updated_at: datetime

    @property
    def is_in_stock(self) -> bool:
        """Check if item is in stock."""
        return self.quantity > 0


class InventoryListResponseDTO(BaseModel):
    """DTO for paginated inventory list response."""

    model_config = ConfigDict(from_attributes=True)

    items: list[InventoryItemResponseDTO]
    total_count: int
    page: int
    page_size: int
    total_pages: int


class NodeHeartbeatDTO(BaseModel):
    """DTO for node heartbeat message."""

    model_config = ConfigDict(from_attributes=True)

    node_id: str = Field(..., description="Unique node identifier")
    node_name: str | None = Field(None, description="Node name")
    node_type: str = Field(default="replica", description="Node type")
    host: str | None = Field(None, description="Host address")
    port: int | None = Field(None, description="Port number")
    is_active: bool = Field(default=True, description="Node active status")
    sync_enabled: bool = Field(default=True, description="Sync enabled")
    sync_interval_seconds: int = Field(default=60, ge=1, description="Sync interval")
    capabilities: dict[str, Any] = Field(default_factory=dict, description="Node capabilities")

    @field_validator("host")
    @classmethod
    def validate_host(cls, v: str | None) -> str | None:
        """Validate and normalize host."""
        if v is None:
            return None
        return v.strip().lower()


class NodeStatusDTO(BaseModel):
    """DTO for node status response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    node_id: str
    node_name: str | None
    node_type: str
    host: str | None
    port: int | None
    is_active: bool
    lease_expires_at: datetime | None
    last_heartbeat: datetime | None
    sync_enabled: bool
    last_sync_at: datetime | None
    load_factor: float
    capabilities: dict[str, Any]
    created_at: datetime
    updated_at: datetime

    @property
    def is_lease_valid(self) -> bool:
        """Check if node lease is still valid."""
        if self.lease_expires_at is None:
            return True
        return datetime.utcnow() < self.lease_expires_at


class AuditEventDTO(BaseModel):
    """DTO for audit event."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    event_type: str
    correlation_id: str | None
    idempotency_key: str | None
    actor_type: str
    actor_id: str | None
    resource_type: str
    resource_id: str | None
    action: str
    description: str | None
    payload: dict[str, Any]
    metadata: dict[str, Any] = Field(validation_alias=AliasChoices("extra_data", "metadata"))
    status: str
    error_message: str | None
    source_ip: str | None
    user_agent: str | None
    occurred_at: datetime


class HealthResponseDTO(BaseModel):
    """DTO for health check response."""

    model_config = ConfigDict(from_attributes=True)

    status: str = Field(..., description="Health status")
    version: str = Field(..., description="Service version")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Check timestamp")


class ReadinessResponseDTO(BaseModel):
    """DTO for readiness check response."""

    model_config = ConfigDict(from_attributes=True)

    ready: bool = Field(..., description="Ready status")
    checks: dict[str, bool] = Field(default_factory=dict, description="Individual health checks")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Check timestamp")


class ErrorResponseDTO(BaseModel):
    """DTO for error responses."""

    model_config = ConfigDict(from_attributes=True)

    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: dict[str, Any] | None = Field(None, description="Error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
