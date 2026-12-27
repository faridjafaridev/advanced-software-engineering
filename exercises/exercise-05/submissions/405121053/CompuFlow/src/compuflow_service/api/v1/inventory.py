"""
Inventory API endpoints.
Implements inventory management for component stock tracking.
"""

from datetime import datetime
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from compuflow_service.application.inventory_service import InventoryService
from compuflow_service.application.audit_service import AuditService
from compuflow_service.database import get_db_session
from compuflow_service.contracts.dtos import (
    InventoryItemCreateDTO,
    InventoryItemResponseDTO,
    InventoryListResponseDTO,
)

router = APIRouter(
    prefix="/inventory",
    tags=["inventory"],
)


def get_context_id(request: Request) -> str:
    """Extract or generate a correlation ID from the request."""
    return request.headers.get("X-Correlation-ID", str(uuid4()))


async def record_audit(
    session: AsyncSession,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    request: Request | None = None,
):
    """Record an audit event for an action."""
    audit = AuditService(session=session)
    await audit.record(
        event_type="inventory",
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        actor_type="api",
        correlation_id=get_context_id(request) if request else None,
    )


@router.post(
    "",
    response_model=InventoryItemResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Create an inventory item",
)
async def create_inventory_item(
    data: InventoryItemCreateDTO,
    session: AsyncSession = Depends(get_db_session),
    request: Request = None,
):
    """
    Create a new inventory item.

    This registers a component instance in the inventory tracking system.
    """
    service = InventoryService(session)

    # Check if SKU already exists
    if data.sku:
        existing = await service.get_by_sku(data.sku)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Inventory item with SKU '{data.sku}' already exists",
            )

    item = await service.create_item(data)

    # Record audit event
    await record_audit(session, "create", "inventory_item", item.id, request)

    return item


@router.get(
    "/{item_id}",
    response_model=InventoryItemResponseDTO,
    summary="Get an inventory item by ID",
)
async def get_inventory_item(
    item_id: str,
    session: AsyncSession = Depends(get_db_session),
):
    """Get an inventory item by its unique identifier."""
    service = InventoryService(session)
    item = await service.get(item_id)

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inventory item with ID '{item_id}' not found",
        )

    return item


@router.get(
    "/sku/{sku}",
    response_model=InventoryItemResponseDTO,
    summary="Get an inventory item by SKU",
)
async def get_inventory_item_by_sku(
    sku: str,
    session: AsyncSession = Depends(get_db_session),
):
    """Get an inventory item by its SKU."""
    service = InventoryService(session)
    item = await service.get_by_sku(sku)

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inventory item with SKU '{sku}' not found",
        )

    return item


@router.get(
    "/component/{component_id}",
    response_model=list[InventoryItemResponseDTO],
    summary="Get all items for a component",
)
async def get_inventory_by_component(
    component_id: str,
    session: AsyncSession = Depends(get_db_session),
):
    """Get all inventory items for a specific component."""
    service = InventoryService(session)
    items = await service.get_by_component(component_id)
    return items


@router.get(
    "",
    response_model=InventoryListResponseDTO,
    summary="List all inventory items",
)
async def list_inventory(
    component_id: str | None = Query(default=None, description="Filter by component ID"),
    status: str | None = Query(default=None, description="Filter by status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_db_session),
):
    """
    List all inventory items with pagination and filtering.

    Can filter by component ID and/or status.
    """
    offset = (page - 1) * page_size

    if component_id or status:
        items, total_count = await InventoryService(session).list(
            component_id=component_id,
            status=status,
            limit=page_size,
            offset=offset,
        )
        total_pages = (total_count + page_size - 1) // page_size if total_count > 0 else 1
    else:
        response = await InventoryService(session).get_paginated(limit=page_size, offset=offset)
        items = response.items
        total_count = response.total_count
        total_pages = response.total_pages

    return InventoryListResponseDTO(
        items=items,
        total_count=total_count,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.patch(
    "/{item_id}/quantity",
    response_model=InventoryItemResponseDTO,
    summary="Update item quantity",
)
async def update_quantity(
    item_id: str,
    quantity: int = Query(..., ge=0),
    session: AsyncSession = Depends(get_db_session),
    request: Request = None,
):
    """Update the quantity of an inventory item."""
    service = InventoryService(session)
    item = await service.update_quantity(item_id, quantity)

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inventory item with ID '{item_id}' not found",
        )

    await record_audit(session, "update_quantity", "inventory_item", item.id, request)
    return item


@router.post(
    "/{item_id}/quantity/increment",
    response_model=InventoryItemResponseDTO,
    summary="Increment item quantity",
)
async def increment_quantity(
    item_id: str,
    amount: int = Query(default=1, gt=0),
    session: AsyncSession = Depends(get_db_session),
    request: Request = None,
):
    """Increment the quantity of an inventory item."""
    service = InventoryService(session)
    item = await service.increment_quantity(item_id, amount)

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inventory item with ID '{item_id}' not found",
        )

    await record_audit(session, "increment_quantity", "inventory_item", item.id, request)
    return item


@router.post(
    "/{item_id}/quantity/decrement",
    response_model=InventoryItemResponseDTO,
    summary="Decrement item quantity",
)
async def decrement_quantity(
    item_id: str,
    amount: int = Query(default=1, gt=0),
    session: AsyncSession = Depends(get_db_session),
    request: Request = None,
):
    """Decrement the quantity of an inventory item."""
    service = InventoryService(session)
    item = await service.decrement_quantity(item_id, amount)

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inventory item with ID '{item_id}' not found",
        )

    await record_audit(session, "decrement_quantity", "inventory_item", item.id, request)
    return item


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an inventory item",
)
async def delete_inventory_item(
    item_id: str,
    session: AsyncSession = Depends(get_db_session),
    request: Request = None,
):
    """Delete an inventory item."""
    service = InventoryService(session)
    deleted = await service.delete(item_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inventory item with ID '{item_id}' not found",
        )

    await record_audit(session, "delete", "inventory_item", item_id, request)
    return None


@router.get(
    "/{component_id}/summary",
    response_model=dict[str, Any],
    summary="Get stock summary for a component",
)
async def get_stock_summary(
    component_id: str,
    session: AsyncSession = Depends(get_db_session),
):
    """Get stock summary for a specific component."""
    service = InventoryService(session)
    return await service.get_stock_summary(component_id)
