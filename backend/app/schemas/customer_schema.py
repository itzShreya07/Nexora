# backend/app/schemas/customer_schema.py

from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class CustomerBase(BaseModel):
    full_name: str
    email: str
    phone: str
    home_city: str
    home_state: str
    kyc_verified: bool = True


class CustomerCreate(CustomerBase):
    customer_id: str


class CustomerResponse(CustomerBase):
    customer_id: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
