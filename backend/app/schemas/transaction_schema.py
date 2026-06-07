# backend/app/schemas/transaction_schema.py

from pydantic import BaseModel


class TransactionCreate(BaseModel):

    transaction_id: str
    customer_id: str
    account_id: str

    amount: float
    transaction_type: str

    beneficiary_account: str

    merchant_id: str | None = None

    city: str
    state: str

    device_id: str
    ip_address: str

    channel: str

    is_international: bool = False