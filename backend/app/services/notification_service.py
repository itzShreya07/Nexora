# backend/app/services/notification_service.py

import logging
import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.notification import Notification

logger = logging.getLogger("app.services.notification_service")


class NotificationService:
    """
    Service layer for notification management.
    Handles creation, delivery status tracking, and retrieval of notifications.
    """

    def create_notification(
        self,
        db: Session,
        notification_type: str,
        recipient: str,
        message: str,
        status: str = "PENDING",
    ) -> Notification:
        """
        Creates and persists a new notification record.
        
        Args:
            db: SQLAlchemy session
            notification_type: EMAIL, SMS, CASE, SYSTEM
            recipient: Email address or identifier
            message: Notification message body
            status: Initial status (default: PENDING)
        """
        notification = Notification(
            notification_id=str(uuid.uuid4()),
            notification_type=notification_type.upper(),
            recipient=recipient,
            message=message,
            status=status,
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)

        logger.info(
            f"Notification created: {notification.notification_id} "
            f"[{notification_type}] → {recipient}"
        )
        return notification

    def get_notifications(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 50,
        status: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Returns paginated notification list with optional status filter.
        """
        query = db.query(Notification)

        if status:
            query = query.filter(Notification.status == status.upper())

        total = query.count()
        notifications = (
            query.order_by(Notification.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "notifications": notifications,
        }

    def get_pending_count(self, db: Session) -> int:
        """
        Returns the count of PENDING notifications.
        Lightweight call for sidebar badge rendering.
        """
        return db.query(Notification).filter(Notification.status == "PENDING").count()

    def mark_as_sent(self, db: Session, notification_id: str) -> Optional[Notification]:
        """
        Marks a notification as SENT.
        """
        notification = (
            db.query(Notification)
            .filter(Notification.notification_id == notification_id)
            .first()
        )
        if not notification:
            return None

        notification.status = "SENT"
        db.commit()
        db.refresh(notification)
        return notification

    def mark_as_failed(self, db: Session, notification_id: str) -> Optional[Notification]:
        """
        Marks a notification as FAILED.
        """
        notification = (
            db.query(Notification)
            .filter(Notification.notification_id == notification_id)
            .first()
        )
        if not notification:
            return None

        notification.status = "FAILED"
        db.commit()
        db.refresh(notification)
        return notification

    def send_case_notification(
        self,
        db: Session,
        case_id: str,
        message: str,
        recipient: str = "fraud-team@nexora.com",
    ) -> Notification:
        """
        Sends a case-related notification to the fraud team.
        """
        return self.create_notification(
            db=db,
            notification_type="CASE",
            recipient=recipient,
            message=message,
        )

    def send_system_alert(
        self,
        db: Session,
        message: str,
        recipient: str = "fraud-team@nexora.com",
    ) -> Notification:
        """
        Sends a system alert notification.
        """
        return self.create_notification(
            db=db,
            notification_type="SYSTEM",
            recipient=recipient,
            message=message,
        )


notification_service = NotificationService()
