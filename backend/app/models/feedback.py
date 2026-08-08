# backend/app/models/feedback.py

from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Feedback(Base):
    __tablename__ = "feedbacks"

    feedback_id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
        index=True,
    )

    transaction_id: Mapped[str] = mapped_column(
        ForeignKey("transactions.transaction_id"),
        nullable=False,
        unique=True,
    )

    investigator: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    label: Mapped[str] = mapped_column(
        String(30),  # FRAUD, FALSE_POSITIVE, FALSE_NEGATIVE
        nullable=False,
    )

    notes: Mapped[str] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )

    # Relationship to Transaction
    transaction = relationship("Transaction")
