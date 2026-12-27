"""Shared data models for service-oriented architecture."""

from datetime import datetime

from pydantic import BaseModel, Field


class ServiceStatus(str):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


class BaseResponse(BaseModel):
    success: bool = True
    message: str | None = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
