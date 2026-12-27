"""
Component API endpoints.
Implements CRUD and search operations for components.
"""

from datetime import datetime
from typing import Any
from uuid import uuid4

from fastapi import Body, APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from compuflow_service.application.component_service import ComponentService
from compuflow_service.config import Settings, get_settings
from compuflow_service.contracts.dtos import (
    ComponentCreateDTO,
    ComponentResponseDTO,
    ComponentSearchRequestDTO,
)
from compuflow_service.database import get_db_session
from compuflow_service.domain.models import ComponentStatus, ComponentType
from compuflow_service.logging_config import get_logger

router = APIRouter(
    prefix="/components",
    tags=["components"],
)

logger = get_logger(__name__)


def get_context_id(request: Request) -> str:
    """Extract or generate a correlation ID from the request."""
    return request.headers.get("X-Correlation-ID", str(uuid4()))


async def record_audit(
    service: ComponentService,
    session: AsyncSession,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    request: Request | None = None,
):
    """Record an audit event for an action."""
    from compuflow_service.application.audit_service import AuditService
    audit = AuditService(session=session)
    await audit.record(
        event_type="component",
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        actor_type="api",
        correlation_id=get_context_id(request) if request else None,
    )


@router.post(
    "",
    response_model=ComponentResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new component",
)
async def create_component(
    data: ComponentCreateDTO,
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
):
    """
    Create a new component in the registry.

    The component will be created with the specified type, namespace, and properties.
    """
    service = ComponentService(session)

    # Check if component already exists
    existing = await service.get_by_full_name(data.namespace, data.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Component '{data.namespace}/{data.name}' already exists",
        )

    component = await service.create(data)

    # Record audit event
    await record_audit(service, session, "create", "component", component.id)

    logger.info("component.created", component_id=component.id, name=component.name)
    return component


@router.get(
    "/search",
    response_model=list[ComponentResponseDTO],
    summary="Search components",
)
async def search_components(
    query: str | None = Query(default=None, description="Search query"),
    component_type: ComponentType | None = Query(default=None),
    status: ComponentStatus | None = Query(default=None),
    namespace: str | None = Query(default=None),
    author: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    sort_by: str = Query(default="created_at"),
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Search components with various filters.

    Supports filtering by type, status, namespace, and author.
    Results can be sorted by various fields.
    """
    request = ComponentSearchRequestDTO(
        query=query,
        component_type=component_type,
        status=status,
        namespace=namespace,
        author=author,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    service = ComponentService(session)
    components, _ = await service.search(request)
    return components


@router.get(
    "/{component_id}",
    response_model=ComponentResponseDTO,
    summary="Get a component by ID",
)
async def get_component(
    component_id: str,
    session: AsyncSession = Depends(get_db_session),
):
    """Get a component by its unique identifier."""
    service = ComponentService(session)
    component = await service.get(component_id)

    if component is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Component with ID '{component_id}' not found",
        )

    return component


@router.get(
    "/{namespace}/{name}",
    response_model=ComponentResponseDTO,
    summary="Get a component by namespace and name",
)
async def get_component_by_name(
    namespace: str,
    name: str,
    session: AsyncSession = Depends(get_db_session),
):
    """Get a component by its namespace and name."""
    service = ComponentService(session)
    component = await service.get_by_full_name(namespace, name)

    if component is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Component '{namespace}/{name}' not found",
        )

    return component


@router.get(
    "",
    response_model=list[ComponentResponseDTO],
    summary="List all components",
)
async def list_components(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db_session),
):
    """
    List all components with pagination.

    Results are ordered by creation date (newest first).
    """
    service = ComponentService(session)
    components, _ = await service.list(limit=limit, offset=offset)
    return components


@router.patch(
    "/{component_id}",
    response_model=ComponentResponseDTO,
    summary="Update a component",
)
async def update_component(
    component_id: str,
    updates: dict[str, Any],
    session: AsyncSession = Depends(get_db_session),
):
    """
    Update a component's properties.

    Only provided fields will be updated.
    """
    service = ComponentService(session)
    component = await service.update(component_id, updates)

    if component is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Component with ID '{component_id}' not found",
        )

    return component


@router.patch(
    "/{component_id}/status",
    response_model=ComponentResponseDTO,
    summary="Update component status",
)
async def update_component_status(
    component_id: str,
    status: ComponentStatus = Body(..., embed=True),
    session: AsyncSession = Depends(get_db_session),
):
    """Update a component's status (ACTIVE, DEPRECATED, OBSOLETE, EXPERIMENTAL)."""
    service = ComponentService(session)
    component = await service.update_status(component_id, status)

    if component is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Component with ID '{component_id}' not found",
        )

    return component


@router.delete(
    "/{component_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a component",
)
async def delete_component(
    component_id: str,
    session: AsyncSession = Depends(get_db_session),
):
    """
    Delete a component from the registry.

    This will also delete all associated versions and inventory items.
    """
    service = ComponentService(session)
    deleted = await service.delete(component_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Component with ID '{component_id}' not found",
        )

    return None
