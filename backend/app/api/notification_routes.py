import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.models.notification import Notification

from app.schemas.notification_schema import (
    NotificationCreate,
    NotificationUpdate,
)

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)


@router.post("/")
def create_notification(
    payload: NotificationCreate,
    db: Session = Depends(get_db),
):

    notification = Notification(
        notification_id=str(uuid.uuid4()),
        notification_type=payload.notification_type,
        recipient=payload.recipient,
        message=payload.message,
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    return notification


@router.get("/")
def get_notifications(
    db: Session = Depends(get_db),
):

    return db.query(Notification).all()


@router.get("/{notification_id}")
def get_notification(
    notification_id: str,
    db: Session = Depends(get_db),
):

    notification = (
        db.query(Notification)
        .filter(
            Notification.notification_id
            == notification_id
        )
        .first()
    )

    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found",
        )

    return notification


@router.patch("/{notification_id}")
def update_notification(
    notification_id: str,
    payload: NotificationUpdate,
    db: Session = Depends(get_db),
):

    notification = (
        db.query(Notification)
        .filter(
            Notification.notification_id
            == notification_id
        )
        .first()
    )

    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found",
        )

    notification.status = payload.status

    db.commit()
    db.refresh(notification)

    return notification