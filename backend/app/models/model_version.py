# backend/app/models/model_version.py

from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ModelVersion(Base):
    __tablename__ = "model_versions"

    version_id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
        index=True,
    )

    version: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )

    model_path: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    trained_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )

    dataset_size: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    precision: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    recall: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    f1: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    roc_auc: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    accuracy: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
    )
