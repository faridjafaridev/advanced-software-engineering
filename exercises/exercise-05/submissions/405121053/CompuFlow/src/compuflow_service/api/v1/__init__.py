"""
Version 1 API endpoints.
"""

from compuflow_service.api.v1.component import router as component_router
from compuflow_service.api.v1.health import router as health_router
from compuflow_service.api.v1.inventory import router as inventory_router
from compuflow_service.api.v1.node import router as node_router

__all__ = [
    "component_router",
    "health_router",
    "inventory_router",
    "node_router",
]
