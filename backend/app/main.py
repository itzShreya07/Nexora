# backend/app/main.py

from fastapi import FastAPI

from app.core.database import Base, engine

# Import models so SQLAlchemy registers them
from app.models.customer import Customer
from app.models.account import Account
from app.models.transaction import Transaction
from app.models.merchant import Merchant
from app.models.device import Device
from app.models.risk_score import RiskScore

app = FastAPI(title="Nexora")


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)