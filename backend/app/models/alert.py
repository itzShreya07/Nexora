from sqlalchemy import Column, String, DateTime
from sqlalchemy.sql import func

from app.core.database import Base


class Alert(Base):

    __tablename__ = "alerts"

    alert_id = Column(
        String,
        primary_key=True,
    )

    transaction_id = Column(
        String,
        nullable=False,
    )

    risk_level = Column(
        String,
        nullable=False,
    )

    message = Column(
        String,
        nullable=False,
    )

    status = Column(
        String,
        default="OPEN",
    )

    created_at = Column(
        DateTime,
        server_default=func.now(),
    )