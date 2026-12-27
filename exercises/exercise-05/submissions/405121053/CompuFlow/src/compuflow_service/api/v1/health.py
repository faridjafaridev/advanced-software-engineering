"""
Health and readiness endpoints for service monitoring.
Implements standard health check patterns from distributed systems engineering.
"""

from datetime import datetime

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from compuflow_service.config import Settings, get_settings
from compuflow_service.contracts.dtos import (
    HealthResponseDTO,
    ReadinessResponseDTO,
)
from compuflow_service.database import get_db_session
from compuflow_service.domain.models import Component, DistributedNode

router = APIRouter(
    prefix="/health",
    tags=["health"],
)


@router.get("", response_model=HealthResponseDTO, summary="Health check")
async def health_check(
    settings: Settings = Depends(get_settings),
):
    """
    Liveness probe endpoint.

    Returns the basic health status of the service.
    Used by orchestration platforms (Kubernetes, Docker) to determine if the service is running.
    """
    return HealthResponseDTO(
        status="healthy",
        version=settings.service_version,
        timestamp=datetime.utcnow(),
    )


@router.get("/ready", response_model=ReadinessResponseDTO, summary="Readiness check")
async def readiness_check(
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
):
    """
    Readiness probe endpoint.

    Checks if the service is ready to accept traffic.
    Verifies database connectivity and other critical dependencies.
    """
    checks = {}

    # Database connectivity check
    try:
        await session.execute(select(Component).limit(1))
        checks["database"] = True
    except Exception:
        checks["database"] = False

    # Configuration check
    try:
        _ = settings.secret_key
        checks["config"] = True
    except Exception:
        checks["config"] = False

    # Node registration check (optional, can be empty in single-node setups)
    try:
        await session.execute(select(DistributedNode).limit(1))
        checks["nodes"] = True
    except Exception:
        checks["nodes"] = False

    is_ready = all(checks.values())

    return ReadinessResponseDTO(
        ready=is_ready,
        checks=checks,
        timestamp=datetime.utcnow(),
    )


@router.get("/version", response_model=dict, summary="Get service version")
async def get_version(
    settings: Settings = Depends(get_settings),
):
    """
    Get the current version of the service.
    """
    return {
        "version": settings.service_version,
        "environment": settings.environment,
        "service_name": settings.service_name,
    }
