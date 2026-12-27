"""
Main API routes - orchestrates all endpoint routers.
"""

from fastapi import APIRouter

from compuflow_service.api.v1 import component_router, inventory_router, node_router, health_router

api_router = APIRouter()

# Include all version 1 routers
api_router.include_router(health_router, prefix="/api/v1")
api_router.include_router(component_router, prefix="/api/v1")
api_router.include_router(inventory_router, prefix="/api/v1")
api_router.include_router(node_router, prefix="/api/v1")
