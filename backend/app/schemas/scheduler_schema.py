# backend/app/schemas/scheduler_schema.py

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class SchedulerJobResponse(BaseModel):
    id: str
    name: str
    enabled: bool
    cron_expression: str
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    duration: Optional[int] = None
    status: str
    last_error: Optional[str] = None
    execution_count: int

    class Config:
        from_attributes = True


class JobHistoryResponse(BaseModel):
    id: str
    name: str
    timestamp: datetime
    duration: int
    status: str
    error: Optional[str] = None
