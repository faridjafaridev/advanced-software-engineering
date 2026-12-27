"""
Contracts layer - DTOs and interfaces for API boundary definitions.
Implements interface patterns from Sommerville Ch. 17 (CBSE).
"""

from compuflow_service.contracts.dtos import (
    ComponentCreateDTO,
    ComponentResponseDTO,
    ComponentSearchRequestDTO,
    ComponentVersionCreateDTO,
    ComponentVersionResponseDTO,
    CompatibilityCheckRequestDTO,
    CompatibilityReportDTO,
    InventoryItemCreateDTO,
    InventoryItemResponseDTO,
    InventoryListResponseDTO,
    NodeHeartbeatDTO,
    NodeStatusDTO,
    AuditEventDTO,
)
from compuflow_service.contracts.interfaces import (
    IComponentRepository,
    IComponentVersionRepository,
    IInventoryRepository,
    INodeRepository,
    IAuditService,
    ICompatibilityChecker,
)

__all__ = [
    # DTOs
    "ComponentCreateDTO",
    "ComponentResponseDTO",
    "ComponentSearchRequestDTO",
    "ComponentVersionCreateDTO",
    "ComponentVersionResponseDTO",
    "CompatibilityCheckRequestDTO",
    "CompatibilityReportDTO",
    "InventoryItemCreateDTO",
    "InventoryItemResponseDTO",
    "InventoryListResponseDTO",
    "NodeHeartbeatDTO",
    "NodeStatusDTO",
    "AuditEventDTO",
    # Interfaces
    "IComponentRepository",
    "IComponentVersionRepository",
    "IInventoryRepository",
    "INodeRepository",
    "IAuditService",
    "ICompatibilityChecker",
]
