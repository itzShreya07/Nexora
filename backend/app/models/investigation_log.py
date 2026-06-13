from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.sql import func

from app.core.database import Base


class InvestigationLog(Base):

    __tablename__ = "investigation_logs"

    log_id = Column(
        String,
        primary_key=True,
    )

    case_id = Column(
        String,
        nullable=False,
    )

    investigator = Column(
        String,
        nullable=False,
    )

    action = Column(
        String,
        nullable=False,
    )

    notes = Column(
        Text,
        nullable=False,
    )

    created_at = Column(
        DateTime,
        server_default=func.now(),
    )