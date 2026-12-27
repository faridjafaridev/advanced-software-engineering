"""
Distributed Node API endpoints.
Implements node registration, heartbeat, and cluster management.
"""

from datetime import datetime
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from compuflow_service.application.node_service import NodeService
from compuflow_service.application.audit_service import AuditService
from compuflow_service.database import get_db_session
from compuflow_service.config import Settings, get_settings
from compuflow_service.contracts.dtos import (
    NodeHeartbeatDTO,
    NodeStatusDTO,
)

router = APIRouter(
    prefix="/nodes",
    tags=["nodes"],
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
        event_type="node",
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        actor_type="api",
        correlation_id=get_context_id(request) if request else None,
    )


@router.post(
    "/register",
    response_model=NodeStatusDTO,
    summary="Register or update a node",
)
async def register_node(
    data: NodeHeartbeatDTO,
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
    request: Request = None,
):
    """
    Register or update a distributed node.

    This endpoint is idempotent - it will create a new node or update an existing one.
    Nodes should call this when they start and periodically to maintain their lease.
    """
    service = NodeService(session, settings)
    node = await service.register_node(data)

    await record_audit(session, "register", "node", node.id, request)
    return node


@router.post(
    "/{node_id}/heartbeat",
    response_model=NodeStatusDTO,
    summary="Send a heartbeat for a node",
)
async def send_heartbeat(
    node_id: str,
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
    request: Request = None,
):
    """
    Send a heartbeat for a node.

    This extends the node's lease and updates its status.
    Should be called periodically to keep the node registered.
    """
    service = NodeService(session, settings)
    node = await service.heartbeat(node_id)

    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Node with ID '{node_id}' not found or inactive",
        )

    await record_audit(session, "heartbeat", "node", node.id, request)
    return node


@router.get(
    "/status",
    response_model=dict[str, Any],
    summary="Get overall cluster status",
)
async def get_cluster_status(session: AsyncSession = Depends(get_db_session)):
    """
    Get the overall status of the distributed cluster.

    Returns summary statistics about node health, lease status, and load distribution.
    """
    service = NodeService(session)
    return await service.get_node_status()


@router.get(
    "/{node_id}",
    response_model=NodeStatusDTO,
    summary="Get a node by ID",
)
async def get_node(
    node_id: str,
    session: AsyncSession = Depends(get_db_session),
):
    """Get a node by its database ID."""
    service = NodeService(session)
    node = await service.get_node_by_db_id(node_id)

    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Node with ID '{node_id}' not found",
        )

    return node


@router.get(
    "/external/{external_node_id}",
    response_model=NodeStatusDTO,
    summary="Get a node by external ID",
)
async def get_node_by_external_id(
    external_node_id: str,
    session: AsyncSession = Depends(get_db_session),
):
    """Get a node by its external identifier (node_id field)."""
    service = NodeService(session)
    node = await service.get_node(external_node_id)

    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Node with external ID '{external_node_id}' not found",
        )

    return node


@router.get(
    "",
    response_model=list[NodeStatusDTO],
    summary="List all active nodes",
)
async def list_active_nodes(
    limit: int = Query(default=100, ge=1, le=1000),
    session: AsyncSession = Depends(get_db_session),
):
    """
    List all active nodes with valid leases.

    Results include only nodes that are currently active and not expired.
    """
    service = NodeService(session)
    nodes = await service.list_active_nodes(limit=limit)
    return nodes


@router.delete(
    "/{node_id}",
    summary="Deactivate a node",
)
async def deactivate_node(
    node_id: str,
    session: AsyncSession = Depends(get_db_session),
    request: Request = None,
):
    """Deactivate a node from the cluster."""
    service = NodeService(session)
    deactivated = await service.deactivate_node(node_id)

    if not deactivated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Node with ID '{node_id}' not found",
        )

    await record_audit(session, "deactivate", "node", node_id, request)
    return JSONResponse(content={"status": "deactivated"})


@router.get(
    "/{node_id}/load",
    response_model=NodeStatusDTO,
    summary="Update node load factor",
)
async def update_node_load(
    node_id: str,
    load_factor: float = Query(..., ge=0.0, le=1.0),
    session: AsyncSession = Depends(get_db_session),
):
    """Update the load factor for a node (for load balancing decisions)."""
    service = NodeService(session)
    node = await service.update_node_load(node_id, load_factor)

    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Node with ID '{node_id}' not found",
        )

    return node


@router.post(
    "/sync",
    summary="Sync multiple nodes",
)
async def sync_nodes(
    node_ids: list[str] = Query(...),
    session: AsyncSession = Depends(get_db_session),
):
    """Sync multiple nodes - updates their sync timestamps."""
    service = NodeService(session)
    count = await service.sync_nodes(node_ids)

    return {"synced_count": count, "requested_count": len(node_ids)}
