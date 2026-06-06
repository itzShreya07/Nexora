# backend/app/models/risk_score.py

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Numeric,
    String,
)

from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class RiskScore(Base):
    __tablename__ = "risk_scores"

    risk_score_id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
        index=True,
    )

    transaction_id: Mapped[str] = mapped_column(
        ForeignKey("transactions.transaction_id"),
        nullable=False,
        unique=True,
    )

    rule_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=0,
    )

    ml_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=0,
    )

    aml_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=0,
    )

    graph_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=0,
    )

    unified_risk_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=0,
    )

    risk_level: Mapped[str] = mapped_column(
        String(20),
        default="LOW",
    )

    is_flagged: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
    )

    evaluated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )