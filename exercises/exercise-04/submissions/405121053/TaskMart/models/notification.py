"""Notification Service models."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from db_models.notification import NotificationStatus, NotificationType


class NotificationCreate(BaseModel):
    user_id: int
    type: NotificationType
    subject: str = Field(max_length=200)
    message: str = Field(max_length=2000)


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    type: NotificationType = Field(validation_alias="notification_type")
    subject: str
    message: str
    status: NotificationStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationHealthCheck(BaseModel):
    service: str = "notification-service"
    status: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
