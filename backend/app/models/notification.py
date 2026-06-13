from datetime import datetime

from sqlalchemy import (
    String,
    DateTime,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
)

from app.core.database import Base


class Notification(Base):

    __tablename__ = "notifications"

    notification_id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
    )

    notification_type: Mapped[str] = mapped_column(
        String(50),
    )

    recipient: Mapped[str] = mapped_column(
        String(100),
    )

    message: Mapped[str] = mapped_column(
        String(500),
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="PENDING",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )