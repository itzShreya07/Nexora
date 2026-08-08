# backend/app/schemas/feedback_schema.py

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class FeedbackCreate(BaseModel):
    transaction_id: str = Field(..., description="ID of the evaluated transaction")
    investigator: str = Field(..., description="Name/ID of the investigator providing feedback")
    label: str = Field(..., description="Evaluation label: FRAUD, FALSE_POSITIVE, or FALSE_NEGATIVE")
    notes: Optional[str] = Field(None, description="Optional notes detailing the assessment")


class FeedbackResponse(BaseModel):
    feedback_id: str
    transaction_id: str
    investigator: str
    label: str
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
