# backend/app/api/notification_routes.py

import uuid
import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.notification import Notification
from app.schemas.notification_schema import NotificationCreate, NotificationUpdate

logger = logging.getLogger("app.api.notification_routes")

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)


def _serialize_notification(n: Notification) -> dict:
    """Serialize Notification ORM to JSON-safe dict."""
    return {
        "notification_id": n.notification_id,
        "notification_type": n.notification_type,
        "recipient": n.recipient,
        "message": n.message,
        "status": n.status,
        "created_at": n.created_at.isoformat() if n.created_at else None,
    }


# ==========================================
# GET ALL NOTIFICATIONS (paginated)
# ==========================================
@router.get("/")
def get_notifications(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    status: str | None = Query(None, description="Filter: PENDING, SENT, FAILED"),
):
    """
    Returns paginated notifications list with optional status filter.
    """
    query = db.query(Notification)

    if status:
        query = query.filter(Notification.status == status.upper())

    total = query.count()
    notifications = query.order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "notifications": [_serialize_notification(n) for n in notifications],
    }


# ==========================================
# GET NOTIFICATION COUNT (for sidebar badge)
# ==========================================
@router.get("/count/pending")
def get_pending_notification_count(db: Session = Depends(get_db)):
    """
    Returns count of PENDING notifications for sidebar badge.
    Lightweight endpoint — no pagination overhead.
    """
    count = db.query(Notification).filter(Notification.status == "PENDING").count()
    return {"pending_count": count}


# ==========================================
# CREATE NOTIFICATION — MUST be before /{notification_id}
# ==========================================
@router.post("/")
def create_notification(
    payload: NotificationCreate,
    db: Session = Depends(get_db),
):
    """
    Creates a new notification record.
    """
    notification = Notification(
        notification_id=str(uuid.uuid4()),
        notification_type=payload.notification_type,
        recipient=payload.recipient,
        message=payload.message,
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    return _serialize_notification(notification)


# ==========================================
# GET SINGLE NOTIFICATION — MUST be after fixed paths
# ==========================================
@router.get("/{notification_id}")
def get_notification(
    notification_id: str,
    db: Session = Depends(get_db),
):
    """
    Returns a single notification by ID.
    """
    notification = (
        db.query(Notification)
        .filter(Notification.notification_id == notification_id)
        .first()
    )

    if not notification:
        raise HTTPException(
            status_code=404,
            detail=f"Notification with ID '{notification_id}' not found.",
        )

    return _serialize_notification(notification)


# ==========================================
# UPDATE NOTIFICATION STATUS
# ==========================================
@router.patch("/{notification_id}")
def update_notification(
    notification_id: str,
    payload: NotificationUpdate,
    db: Session = Depends(get_db),
):
    """
    Updates notification status (PENDING → SENT / FAILED).
    """
    notification = (
        db.query(Notification)
        .filter(Notification.notification_id == notification_id)
        .first()
    )

    if not notification:
        raise HTTPException(
            status_code=404,
            detail=f"Notification with ID '{notification_id}' not found.",
        )

    valid_statuses = ["PENDING", "SENT", "FAILED"]
    if payload.status.upper() not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status '{payload.status}'. Must be one of: {valid_statuses}",
        )

    notification.status = payload.status.upper()
    db.commit()
    db.refresh(notification)

    return _serialize_notification(notification)