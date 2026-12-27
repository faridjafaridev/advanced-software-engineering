"""Notification service."""

from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from db_models.notification import Notification, NotificationStatus
from models.notification import (
    NotificationCreate,
    NotificationHealthCheck,
    NotificationResponse,
)

app = FastAPI(title="Notification Service", version="1.0.0")


@app.get("/health")
async def health():
    return NotificationHealthCheck(status="active")


@app.post("/notifications", response_model=NotificationResponse, status_code=201)
async def create_notification(
    notification: NotificationCreate, db: AsyncSession = Depends(get_db)
):
    db_notification = Notification(
        user_id=notification.user_id,
        notification_type=notification.type,
        subject=notification.subject,
        message=notification.message,
    )
    db.add(db_notification)
    await db.commit()
    await db.refresh(db_notification)
    # Delivery is simulated; no email or SMS is sent.
    db_notification.status = NotificationStatus.SENT
    db_notification.sent_at = datetime.now(timezone.utc)
    await db.commit()
    return db_notification


@app.get("/notifications/{notification_id}", response_model=NotificationResponse)
async def get_notification(notification_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Notification).where(Notification.id == notification_id)
    )
    notification = result.scalar_one_or_none()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    return notification


@app.get("/users/{user_id}/notifications", response_model=list[NotificationResponse])
async def get_user_notifications(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Notification)
        .where(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
    )
    return result.scalars().all()
