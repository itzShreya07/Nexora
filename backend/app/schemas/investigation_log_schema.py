from pydantic import BaseModel


class InvestigationLogCreate(BaseModel):

    case_id: str
    investigator: str
    action: str
    notes: str