# backend/app/models/audit_log.py

from datetime import datetime
from sqlalchemy import DateTime, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
        index=True,
    )

    timestamp: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        index=True,
    )

    user_id: Mapped[str] = mapped_column(
        String(100),
        nullable=True,
        index=True,
    )

    username: Mapped[str] = mapped_column(
        String(100),
        nullable=True,
        index=True,
    )

    role: Mapped[str] = mapped_column(
        String(50),
        nullable=True,
    )

    action: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    entity_type: Mapped[str] = mapped_column(
        String(100),
        nullable=True,
        index=True,
    )

    entity_id: Mapped[str] = mapped_column(
        String(100),
        nullable=True,
        index=True,
    )

    status: Mapped[str] = mapped_column(
        String(50),  # SUCCESS, FAILED
        nullable=False,
        index=True,
    )

    ip_address: Mapped[str] = mapped_column(
        String(45),
        nullable=True,
    )

    user_agent: Mapped[str] = mapped_column(
        Text,
        nullable=True,
    )

    request_method: Mapped[str] = mapped_column(
        String(10),
        nullable=True,
    )

    request_path: Mapped[str] = mapped_column(
        String(255),
        nullable=True,
    )

    metadata_json: Mapped[dict] = mapped_column(
        JSON,
        nullable=True,
    )

    duration_ms: Mapped[int] = mapped_column(
        Integer,
        nullable=True,
    )
