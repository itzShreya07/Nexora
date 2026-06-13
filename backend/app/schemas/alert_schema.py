from pydantic import BaseModel


class AlertCreate(BaseModel):

    transaction_id: str
    risk_level: str
    message: str


class AlertUpdate(BaseModel):

    status: str