"""
Compatibility service for checking component compatibility.
Implements version compatibility checking from Sommerville Ch. 18 (Distributed Systems).
"""

import re
from datetime import datetime
from typing import Any

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from compuflow_service.contracts.dtos import (
    CompatibilityCheckRequestDTO,
    CompatibilityReportDTO,
)
from compuflow_service.domain.models import Component, ComponentVersion, component_compatibility


class CompatibilityService:
    """
    Service for checking component compatibility.

    Handles semantic versioning and compatibility matrix operations.
    """

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self._session = session

    async def check_compatibility(
        self,
        component_ids: list[str],
        component_versions: dict[str, str] | None = None,
    ) -> dict[str, dict[str, bool]]:
        """
        Check compatibility between components.

        Returns a matrix of component compatibility.
        """
        if len(component_ids) < 2:
            return {}

        # Build compatibility matrix
        matrix: dict[str, dict[str, bool]] = {
            cid: {other_cid: True for other_cid in component_ids if other_cid != cid}
            for cid in component_ids
        }

        # Get all compatibility rules
        stmt = select(component_compatibility).where(
            component_compatibility.c.component_id.in_(component_ids)
        )
        result = await self._session.execute(stmt)
        compat_rules = result.fetchall()

        for rule in compat_rules:
            source_id = rule.component_id
            target_id = rule.compatible_component_id
            is_compatible = rule.is_compatible

            if source_id in matrix and target_id in matrix[source_id]:
                matrix[source_id][target_id] = is_compatible

            # Check reverse compatibility if explicitly defined
            if target_id in matrix and source_id in matrix[target_id]:
                # Check if bidirectional rule exists
                reverse_stmt = select(component_compatibility).where(
                    and_(
                        component_compatibility.c.component_id == target_id,
                        component_compatibility.c.compatible_component_id == source_id,
                    )
                )
                reverse_result = await self._session.execute(reverse_stmt)
                reverse_rule = reverse_result.fetchone()
                if reverse_rule:
                    matrix[target_id][source_id] = reverse_rule.is_compatible

        return matrix

    async def validate_compatibility_chain(
        self,
        component_ids: list[str],
    ) -> tuple[bool, str | None]:
        """
        Validate that a chain of components are all mutually compatible.

        Returns (is_valid, reason_if_invalid).
        """
        if len(component_ids) < 2:
            return True, None

        matrix = await self.check_compatibility(component_ids)

        # Check all pairs
        for i, source_id in enumerate(component_ids):
            for target_id in component_ids[i + 1:]:
                if source_id in matrix and target_id in matrix.get(source_id, {}):
                    if not matrix[source_id][target_id]:
                        return False, f"Incompatible: {source_id} and {target_id}"

        return True, None

    async def get_compatibility_reason(
        self,
        component_id_a: str,
        component_id_b: str,
    ) -> str | None:
        """Get the reason for incompatibility between two components."""
        stmt = select(component_compatibility).where(
            and_(
                component_compatibility.c.component_id == component_id_a,
                component_compatibility.c.compatible_component_id == component_id_b,
            )
        )
        result = await self._session.execute(stmt)
        rule = result.fetchone()

        if rule is None:
            return "No compatibility rule defined"

        if not rule.is_compatible:
            if rule.reason:
                return rule.reason
            return "Not compatible by design"

        return "Compatible"

    async def suggest_fixes(
        self,
        incompatible_pairs: list[tuple[str, str]],
    ) -> dict[str, str | None]:
        """Suggest fixes for incompatible component pairs."""
        suggestions: dict[str, str | None] = {}

        for source_id, target_id in incompatible_pairs:
            # Get component info
            source_stmt = select(Component).where(Component.id == source_id)
            target_stmt = select(Component).where(Component.id == target_id)

            source_result = await self._session.execute(source_stmt)
            target_result = await self._session.execute(target_stmt)

            source = source_result.scalar_one_or_none()
            target = target_result.scalar_one_or_none()

            suggestions[f"{source_id}->{target_id}"] = (
                f"Consider upgrading {source.name if source else source_id} or "
                f"downgrading {target.name if target else target_id}"
            ) if source and target else "Check version requirements"

        return suggestions

    async def check_version_compatibility(
        self,
        version: str,
        min_version: str | None,
        max_version: str | None,
    ) -> bool:
        """
        Check if a version is within the specified range.

        Implements semver comparison for distributed system version checking.
        """
        if min_version is None and max_version is None:
            return True

        def parse_version(v: str) -> tuple[int, int, int]:
            """Parse semver string to tuple."""
            parts = v.replace("v", "").split(".")
            major = int(parts[0]) if len(parts) > 0 else 0
            minor = int(parts[1]) if len(parts) > 1 else 0
            patch = int(parts[2].split("-")[0]) if len(parts) > 2 else 0
            return (major, minor, patch)

        v = parse_version(version)

        if min_version:
            min_v = parse_version(min_version)
            if v < min_v:
                return False

        if max_version:
            max_v = parse_version(max_version)
            if v > max_v:
                return False

        return True

    async def get_report(
        self,
        request: CompatibilityCheckRequestDTO,
    ) -> CompatibilityReportDTO:
        """Generate a comprehensive compatibility report."""
        matrix = await self.check_compatibility(
            request.component_ids,
            request.component_versions,
        )

        compatible_pairs: list[dict[str, str]] = []
        incompatible_pairs: list[dict[str, str | None]] = []
        warnings: list[dict[str, str]] = []

        # Get component names for readable output
        component_names: dict[str, str] = {}
        stmt = select(Component.id, Component.name).where(
            Component.id.in_(request.component_ids)
        )
        result = await self._session.execute(stmt)
        for cid, name in result.fetchall():
            component_names[cid] = name

        for source_id, targets in matrix.items():
            source_name = component_names.get(source_id, source_id)
            for target_id, is_compatible in targets.items():
                target_name = component_names.get(target_id, target_id)
                if is_compatible:
                    compatible_pairs.append({
                        "source": source_name,
                        "target": target_name,
                        "source_id": source_id,
                        "target_id": target_id,
                    })
                else:
                    reason = await self.get_compatibility_reason(source_id, target_id)
                    incompatible_pairs.append({
                        "source": source_name,
                        "target": target_name,
                        "source_id": source_id,
                        "target_id": target_id,
                        "reason": reason,
                    })

        return CompatibilityReportDTO(
            is_compatible=len(incompatible_pairs) == 0,
            checked_at=datetime.utcnow(),
            component_count=len(request.component_ids),
            compatible_pairs=compatible_pairs,
            incompatible_pairs=incompatible_pairs,
            warnings=warnings,
            reasons={},
        )
