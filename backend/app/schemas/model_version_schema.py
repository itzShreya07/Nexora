# backend/app/schemas/model_version_schema.py

from datetime import datetime
from pydantic import BaseModel, Field


class ModelVersionResponse(BaseModel):
    version_id: str
    version: str
    model_path: str
    trained_at: datetime
    dataset_size: int
    precision: float
    recall: float
    f1: float
    roc_auc: float
    accuracy: float
    is_active: bool

    class Config:
        from_attributes = True
