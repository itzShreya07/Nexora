# backend/app/schemas/risk_schema.py

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class RiskScoreBase(BaseModel):
    transaction_id: str
    rule_score: float
    ml_score: float
    graph_score: float
    unified_risk_score: float
    risk_level: str
    is_flagged: bool


class RiskScoreResponse(RiskScoreBase):
    risk_score_id: str

    class Config:
        from_attributes = True
