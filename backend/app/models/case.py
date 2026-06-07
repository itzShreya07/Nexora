# backend/app/models/case.py

from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    String,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
)

from app.core.database import Base


class Case(Base):
    __tablename__ = "cases"

    case_id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
        index=True,
    )

    transaction_id: Mapped[str] = mapped_column(
        ForeignKey(
            "transactions.transaction_id"
        ),
        nullable=False,
        unique=True,
    )

    risk_score_id: Mapped[str] = mapped_column(
        ForeignKey(
            "risk_scores.risk_score_id"
        ),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="OPEN",
    )

    priority: Mapped[str] = mapped_column(
        String(20),
        default="MEDIUM",
    )

    assigned_to: Mapped[str] = mapped_column(
        String(100),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )