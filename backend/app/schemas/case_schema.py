# backend/app/schemas/case_schema.py

from pydantic import BaseModel


class CaseResponse(BaseModel):

    case_id: str
    transaction_id: str
    status: str
    priority: str


class CaseUpdate(BaseModel):

    status: str
    assigned_to: str | None = None
    comments: str | None = None