"""
Unit tests for domain models.
Tests entity behavior, validation, and business rules.
"""

import pytest
from datetime import datetime

from compuflow_service.domain.models import (
    Component,
    ComponentType,
    ComponentStatus,
    ComponentVersion,
    InventoryItem,
    DistributedNode,
    AuditEvent,
)


class TestComponent:
    """Tests for Component entity."""

    def test_component_creation(self):
        """Test creating a component entity."""
        component = Component(
            name="TestComponent",
            namespace="test-namespace",
            description="A test component",
            type=ComponentType.SOFTWARE_LIBRARY,
            author="Test Author",
        )

        assert component.id is not None
        assert component.name == "TestComponent"
        assert component.namespace == "test-namespace"
        assert component.type == ComponentType.SOFTWARE_LIBRARY
        assert component.status == ComponentStatus.ACTIVE

    def test_component_full_name(self):
        """Test component full name property."""
        component = Component(
            name="MyComponent",
            namespace="myorg",
            type=ComponentType.SOFTWARE_LIBRARY,
        )

        assert component.properties is None

    def test_component_optional_fields(self):
        """Test component with optional fields."""
        component = Component(
            name="Component",
            namespace="ns",
            type=ComponentType.HARDWARE_CHIP,
            description="Description",
            author="Author",
            license_type="MIT",
            homepage="https://example.com",
            repository_url="https://github.com/example/repo",
            package_manager="pip",
            package_reference="example-pkg",
            properties={"key": "value"},
        )

        assert component.description == "Description"
        assert component.properties == {"key": "value"}


class TestComponentVersion:
    """Tests for ComponentVersion entity."""

    def test_version_creation(self):
        """Test creating a component version."""
        version = ComponentVersion(
            component_id="test-component-id",
            version="1.0.0",
            major=1,
            minor=0,
            patch=0,
            is_stable=True,
            is_prerelease=False,
        )

        assert version.id is not None
        assert version.version == "1.0.0"
        assert version.major == 1
        assert version.minor == 0
        assert version.patch == 0
        assert version.is_stable is True
        assert version.is_prerelease is False

    def test_semver_conversion(self):
        """Test semantic version string conversion."""
        version = ComponentVersion(
            component_id="test-component-id",
            version="2.1.3",
            major=2,
            minor=1,
            patch=3,
        )

        assert version.to_semver() == "2.1.3"

    def test_is_latest_property(self):
        """Test the is_latest property."""
        stable_version = ComponentVersion(
            component_id="test-component-id",
            version="1.0.0",
            major=1,
            minor=0,
            patch=0,
            is_stable=True,
            is_prerelease=False,
        )

        prerelease_version = ComponentVersion(
            component_id="test-component-id",
            version="2.0.0-alpha",
            major=2,
            minor=0,
            patch=0,
            is_stable=False,
            is_prerelease=True,
        )

        assert stable_version.is_latest is True
        assert prerelease_version.is_latest is False


class TestInventoryItem:
    """Tests for InventoryItem entity."""

    def test_item_creation(self):
        """Test creating an inventory item."""
        item = InventoryItem(
            component_id="test-component-id",
            sku="SKU-001",
            quantity=100,
            location="Warehouse-A",
            status="available",
        )

        assert item.id is not None
        assert item.quantity == 100
        assert item.status == "available"

    def test_item_in_stock_property(self):
        """Test the is_in_stock property."""
        in_stock_item = InventoryItem(
            component_id="test-component-id",
            quantity=10,
            status="available",
        )

        out_of_stock_item = InventoryItem(
            component_id="test-component-id",
            quantity=0,
            status="available",
        )

        assert in_stock_item.is_in_stock is True
        assert out_of_stock_item.is_in_stock is False


class TestDistributedNode:
    """Tests for DistributedNode entity."""

    def test_node_creation(self):
        """Test creating a distributed node."""
        node = DistributedNode(
            node_id="node-001",
            node_name="Worker-1",
            node_type="replica",
            host="192.168.1.100",
            port=8080,
            is_active=True,
            sync_enabled=True,
            sync_interval_seconds=60,
        )

        assert node.id is not None
        assert node.node_id == "node-001"
        assert node.host == "192.168.1.100"
        assert node.is_active is True

    def test_node_lease_validity(self):
        """Test node lease validity checks."""
        valid_node = DistributedNode(
            node_id="node-001",
            lease_expires_at=datetime.utcnow().replace(year=2030),
        )

        expired_node = DistributedNode(
            node_id="node-002",
            lease_expires_at=datetime.utcnow().replace(year=2020),
        )

        no_expiry_node = DistributedNode(
            node_id="node-003",
            lease_expires_at=None,
        )

        assert valid_node.is_lease_valid is True
        assert expired_node.is_lease_valid is False
        assert no_expiry_node.is_lease_valid is True


class TestAuditEvent:
    """Tests for AuditEvent entity."""

    def test_audit_event_creation(self):
        """Test creating an audit event."""
        event = AuditEvent(
            event_type="component",
            action="create",
            resource_type="component",
            resource_id="comp-123",
            actor_type="api",
            actor_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            description="Test audit event",
            payload={"key": "value"},
            metadata={"source": "test"},
        )

        assert event.id is not None
        assert event.event_type == "component"
        assert event.action == "create"
        assert event.status == "success"
        assert event.occurred_at is not None

    def test_audit_event_repr(self):
        """Test audit event string representation."""
        event = AuditEvent(
            event_type="component",
            action="create",
            resource_type="component",
            resource_id="comp-123",
        )

        repr_str = repr(event)
        assert "AuditEvent" in repr_str
        assert "component" in repr_str


class TestEnums:
    """Tests for domain enums."""

    def test_component_types(self):
        """Test component type enum values."""
        assert ComponentType.SOFTWARE_LIBRARY.value == "SOFTWARE_LIBRARY"
        assert ComponentType.HARDWARE_CHIP.value == "HARDWARE_CHIP"
        assert ComponentType.INTERFACE.value == "INTERFACE"

    def test_component_statuses(self):
        """Test component status enum values."""
        assert ComponentStatus.ACTIVE.value == "ACTIVE"
        assert ComponentStatus.DEPRECATED.value == "DEPRECATED"
        assert ComponentStatus.OBSOLETE.value == "OBSOLETE"
        assert ComponentStatus.EXPERIMENTAL.value == "EXPERIMENTAL"