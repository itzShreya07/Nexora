# backend/app/models/scheduler_job.py

from datetime import datetime
from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class SchedulerJob(Base):
    __tablename__ = "scheduler_jobs"

    id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
    )

    enabled: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
    )

    cron_expression: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    last_run: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=True,
    )

    next_run: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=True,
    )

    duration: Mapped[int] = mapped_column(
        Integer,
        nullable=True,  # duration in milliseconds
    )

    status: Mapped[str] = mapped_column(
        String(50),  # SUCCESS, FAILED, RUNNING, IDLE
        default="IDLE",
    )

    last_error: Mapped[str] = mapped_column(
        Text,
        nullable=True,
    )

    execution_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )
