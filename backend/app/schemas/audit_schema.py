# backend/app/schemas/audit_schema.py

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel


class AuditLogBase(BaseModel):
    user_id: Optional[str] = None
    username: Optional[str] = None
    role: Optional[str] = None
    action: str
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None
    status: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    request_method: Optional[str] = None
    request_path: Optional[str] = None
    metadata_json: Optional[Dict[str, Any]] = None
    duration_ms: Optional[int] = None


class AuditLogCreate(AuditLogBase):
    pass


class AuditLogResponse(AuditLogBase):
    id: str
    timestamp: datetime

    class Config:
        from_attributes = True


from typing import List

class AuditLogListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    logs: List[AuditLogResponse]

