"""
Integration tests for API endpoints.
Tests HTTP request/response handling and integration with database.
"""

import pytest
from fastapi import status

from compuflow_service.domain.models import ComponentType, ComponentStatus


class TestHealthEndpoints:
    """Tests for health check endpoints."""

    async def test_health_check(self, client):
        """Test the health check endpoint returns healthy status."""
        response = client.get("/api/v1/health")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data

    async def test_readiness_check(self, client):
        """Test the readiness check endpoint."""
        response = client.get("/api/v1/health/ready")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "ready" in data
        assert "checks" in data

    async def test_version_endpoint(self, client):
        """Test the version endpoint."""
        response = client.get("/api/v1/health/version")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "version" in data
        assert "service_name" in data


class TestComponentEndpoints:
    """Tests for component CRUD operations."""

    async def test_create_component(self, client):
        """Test creating a component."""
        payload = {
            "name": "TestLibrary",
            "namespace": "testorg",
            "description": "A test library component",
            "type": "SOFTWARE_LIBRARY",
            "author": "Test Author",
            "license_type": "MIT",
        }

        response = client.post("/api/v1/components", json=payload)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == "TestLibrary"
        assert data["namespace"] == "testorg"
        assert data["type"] == "SOFTWARE_LIBRARY"
        assert "id" in data

    async def test_create_duplicate_component(self, client):
        """Test that creating a duplicate component returns conflict."""
        payload = {
            "name": "DuplicateComponent",
            "namespace": "testorg",
            "type": "SOFTWARE_LIBRARY",
        }

        # Create first component
        response1 = client.post("/api/v1/components", json=payload)
        assert response1.status_code == status.HTTP_201_CREATED

        # Try to create duplicate
        response2 = client.post("/api/v1/components", json=payload)
        assert response2.status_code == status.HTTP_409_CONFLICT

    async def test_get_component_by_id(self, client):
        """Test retrieving a component by ID."""
        # Create a component first
        create_payload = {
            "name": "GetTestComponent",
            "namespace": "testorg",
            "type": "SOFTWARE_LIBRARY",
        }
        create_response = client.post("/api/v1/components", json=create_payload)
        component_id = create_response.json()["id"]

        # Get the component
        response = client.get(f"/api/v1/components/{component_id}")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == component_id
        assert data["name"] == "GetTestComponent"

    async def test_get_nonexistent_component(self, client):
        """Test retrieving a non-existent component."""
        response = client.get("/api/v1/components/nonexistent-id")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    async def test_get_component_by_name(self, client):
        """Test retrieving a component by namespace and name."""
        # Create a component first
        create_payload = {
            "name": "ByNameComponent",
            "namespace": "byname-ns",
            "type": "SOFTWARE_FRAMEWORK",
        }
        create_response = client.post("/api/v1/components", json=create_payload)

        # Get by namespace and name
        response = client.get("/api/v1/components/byname-ns/ByNameComponent")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "ByNameComponent"
        assert data["namespace"] == "byname_ns"

    async def test_list_components(self, client):
        """Test listing components."""
        # Create a few components
        for i in range(3):
            payload = {
                "name": f"ListComponent-{i}",
                "namespace": "list-test",
                "type": "SOFTWARE_LIBRARY",
            }
            client.post("/api/v1/components", json=payload)

        response = client.get("/api/v1/components")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3

    async def test_search_components(self, client):
        """Test searching for components."""
        # Create components with different types
        payload1 = {
            "name": "SearchTest-Framework",
            "namespace": "search-test",
            "type": "SOFTWARE_FRAMEWORK",
        }
        payload2 = {
            "name": "SearchTest-Library",
            "namespace": "search-test",
            "type": "SOFTWARE_LIBRARY",
        }

        client.post("/api/v1/components", json=payload1)
        client.post("/api/v1/components", json=payload2)

        # Search by type
        response = client.get(
            "/api/v1/components/search",
            params={"component_type": "SOFTWARE_LIBRARY"}
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)

    async def test_update_component(self, client):
        """Test updating a component."""
        # Create a component
        create_payload = {
            "name": "UpdateTest",
            "namespace": "update-test",
            "type": "SOFTWARE_LIBRARY",
        }
        create_response = client.post("/api/v1/components", json=create_payload)
        component_id = create_response.json()["id"]

        # Update the component
        update_payload = {"description": "Updated description"}
        response = client.patch(
            f"/api/v1/components/{component_id}",
            json=update_payload
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["description"] == "Updated description"

    async def test_update_component_status(self, client):
        """Test updating component status."""
        # Create a component
        create_payload = {
            "name": "StatusUpdate",
            "namespace": "status-test",
            "type": "SOFTWARE_LIBRARY",
        }
        create_response = client.post("/api/v1/components", json=create_payload)
        component_id = create_response.json()["id"]

        # Update status
        response = client.patch(
            f"/api/v1/components/{component_id}/status",
            json={"status": "DEPRECATED"}
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "DEPRECATED"

    async def test_delete_component(self, client):
        """Test deleting a component."""
        # Create a component
        create_payload = {
            "name": "DeleteTest",
            "namespace": "delete-test",
            "type": "SOFTWARE_LIBRARY",
        }
        create_response = client.post("/api/v1/components", json=create_payload)
        component_id = create_response.json()["id"]

        # Delete the component
        delete_response = client.delete(f"/api/v1/components/{component_id}")

        assert delete_response.status_code == status.HTTP_204_NO_CONTENT

        # Verify it's deleted
        get_response = client.get(f"/api/v1/components/{component_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND


class TestInventoryEndpoints:
    """Tests for inventory management endpoints."""

    async def test_create_inventory_item(self, client):
        """Test creating an inventory item."""
        # Create a component first
        component_payload = {
            "name": "InventoryComponent",
            "namespace": "inv-test",
            "type": "SOFTWARE_LIBRARY",
        }
        component_response = client.post("/api/v1/components", json=component_payload)
        component_id = component_response.json()["id"]

        # Create inventory item
        item_payload = {
            "component_id": component_id,
            "sku": "INV-SKU-001",
            "quantity": 50,
            "location": "Warehouse-A",
        }

        response = client.post("/api/v1/inventory", json=item_payload)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["component_id"] == component_id
        assert data["sku"] == "INV-SKU-001"
        assert data["quantity"] == 50

    async def test_create_duplicate_sku(self, client):
        """Test that duplicate SKUs are rejected."""
        # Create a component
        component_payload = {
            "name": "DuplicateSKU",
            "namespace": "dup-test",
            "type": "SOFTWARE_LIBRARY",
        }
        component_response = client.post("/api/v1/components", json=component_payload)
        component_id = component_response.json()["id"]

        # Create first item
        item_payload = {
            "component_id": component_id,
            "sku": "DUPLICATE-SKU",
            "quantity": 10,
        }
        client.post("/api/v1/inventory", json=item_payload)

        # Try to create duplicate
        duplicate_payload = {
            "component_id": component_id,
            "sku": "DUPLICATE-SKU",
            "quantity": 20,
        }
        response = client.post("/api/v1/inventory", json=duplicate_payload)

        assert response.status_code == status.HTTP_409_CONFLICT

    async def test_get_inventory_item(self, client):
        """Test getting an inventory item."""
        # Create item
        item_payload = {
            "component_id": "some-component-id",
            "sku": "GET-SKU",
            "quantity": 100,
        }
        create_response = client.post("/api/v1/inventory", json=item_payload)
        item_id = create_response.json()["id"]

        # Get item
        response = client.get(f"/api/v1/inventory/{item_id}")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == item_id
        assert data["sku"] == "GET-SKU"

    async def test_update_quantity(self, client):
        """Test updating inventory quantity."""
        # Create item
        item_payload = {
            "component_id": "some-component-id",
            "sku": "QUANTITY-SKU",
            "quantity": 50,
        }
        create_response = client.post("/api/v1/inventory", json=item_payload)
        item_id = create_response.json()["id"]

        # Update quantity
        response = client.patch(
            f"/api/v1/inventory/{item_id}/quantity",
            params={"quantity": 75}
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["quantity"] == 75

    async def test_list_inventory_with_pagination(self, client):
        """Test listing inventory items with pagination."""
        response = client.get(
            "/api/v1/inventory",
            params={"page": 1, "page_size": 10}
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "items" in data
        assert "total_count" in data
        assert "page" in data
        assert "total_pages" in data


class TestNodeEndpoints:
    """Tests for distributed node endpoints."""

    async def test_register_node(self, client):
        """Test registering a new node."""
        node_payload = {
            "node_id": "test-node-001",
            "node_name": "Test Node 1",
            "node_type": "replica",
            "host": "192.168.1.100",
            "port": 8080,
            "is_active": True,
            "sync_enabled": True,
            "sync_interval_seconds": 60,
        }

        response = client.post("/api/v1/nodes/register", json=node_payload)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["node_id"] == "test-node-001"
        assert data["host"] == "192.168.1.100"

    async def test_heartbeat(self, client):
        """Test sending a heartbeat."""
        # Register a node first
        node_payload = {
            "node_id": "heartbeat-node",
            "node_type": "replica",
        }
        client.post("/api/v1/nodes/register", json=node_payload)

        # Send heartbeat
        response = client.post("/api/v1/nodes/heartbeat-node/heartbeat")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["node_id"] == "heartbeat-node"
        assert data["last_heartbeat"] is not None

    async def test_list_active_nodes(self, client):
        """Test listing active nodes."""
        response = client.get("/api/v1/nodes")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)

    async def test_get_cluster_status(self, client):
        """Test getting cluster status."""
        response = client.get("/api/v1/nodes/status")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "total_nodes" in data
        assert "active_nodes" in data


class TestErrorHandling:
    """Tests for error handling."""

    async def test_invalid_component_type(self, client):
        """Test validation of invalid component type."""
        payload = {
            "name": "InvalidType",
            "namespace": "test",
            "type": "INVALID_TYPE",
        }

        response = client.post("/api/v1/components", json=payload)

        # FastAPI should return 422 for validation errors
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    async def test_missing_required_fields(self, client):
        """Test validation of missing required fields."""
        payload = {
            "name": "MissingFields"
            # Missing namespace and type
        }

        response = client.post("/api/v1/components", json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY