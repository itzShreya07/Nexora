# backend/app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine


# Models
from app.models.customer import Customer
from app.models.account import Account
from app.models.transaction import Transaction
from app.models.merchant import Merchant
from app.models.device import Device
from app.models.risk_score import RiskScore
from app.models.case import Case
from app.models.investigation_log import InvestigationLog
from app.models.alert import Alert
from app.models.notification import Notification

# API Routes
from app.api.fraud_routes import (
    router as fraud_router,
)

from app.api.transaction_routes import (
    router as transaction_router,
)

from app.api.case_routes import (
    router as case_router,
)

from app.api.risk_score_routes import (
    router as risk_score_router,
)
from app.api.dashboard_routes import (
    router as dashboard_router,
)
from app.api.investigation_log_routes import (
    router as investigation_log_router,
)
from app.api.alert_routes import (
    router as alert_router,
)
from app.api.notification_routes import (
    router as notification_router,
)
from app.api.reports_routes import (
    router as reports_router,
)
from app.api.graph_routes import (
    router as graph_router,
)

from app.graph.neo4j_client import neo4j_client

app = FastAPI(
    title="Nexora Fraud Detection Platform",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():

    # Create database tables
    Base.metadata.create_all(bind=engine)

    # Lightweight Neo4j connectivity check (logs status without blocking startup)
    neo4j_client.verify_connectivity()


@app.on_event("shutdown")
def shutdown():
    neo4j_client.close()


# Register Routes
app.include_router(
    fraud_router
)

app.include_router(
    transaction_router
)

app.include_router(
    case_router
)

app.include_router(
    risk_score_router
)
app.include_router(
    dashboard_router
)
app.include_router(
    investigation_log_router
)
app.include_router(
    alert_router
)
app.include_router(
    notification_router
)
app.include_router(
    reports_router
)
app.include_router(
    graph_router
)


@app.get("/")
def root():

    return {
        "application": "Nexora",
        "status": "running",
        "version": "1.0.0",
    }