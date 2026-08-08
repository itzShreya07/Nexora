# backend/app/main.py

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.middleware.audit_middleware import AuditLoggingMiddleware

from app.core.database import Base, engine

# Models (must be imported before create_all to register metadata)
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
from app.models.feedback import Feedback
from app.models.model_version import ModelVersion
from app.models.audit_log import AuditLog
from app.models.scheduler_job import SchedulerJob

# API Routers
from app.api.auth_routes import router as auth_router
from app.api.health_routes import router as health_router
from app.api.fraud_routes import router as fraud_router
from app.api.transaction_routes import router as transaction_router
from app.api.case_routes import router as case_router
from app.api.risk_score_routes import router as risk_score_router
from app.api.dashboard_routes import router as dashboard_router
from app.api.investigation_log_routes import router as investigation_log_router
from app.api.alert_routes import router as alert_router
from app.api.notification_routes import router as notification_router
from app.api.reports_routes import router as reports_router
from app.api.graph_routes import router as graph_router
from app.api.aml_routes import router as aml_router
from app.api.feedback_routes import router as feedback_router
from app.api.model_routes import router as model_router
from app.api.audit_routes import router as audit_router

from app.graph.neo4j_client import neo4j_client

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager (replaces deprecated on_event startup/shutdown).
    Runs startup tasks before yield, shutdown tasks after.
    """
    # ── Startup ───────────────────────────────────────────────────────────────
    logger.info("Nexora Fraud Detection Platform — Starting up...")

    # Create all PostgreSQL tables from SQLAlchemy models
    Base.metadata.create_all(bind=engine)
    logger.info("PostgreSQL tables verified / created.")

    # Verify Neo4j connectivity (non-blocking — logs status, never crashes startup)
    neo4j_ok = neo4j_client.verify_connectivity()
    if neo4j_ok:
        logger.info("Neo4j graph database connected successfully.")
    else:
        logger.warning(
            "Neo4j graph database is unreachable. "
            "Graph Intelligence features will be degraded. "
            "Ensure Neo4j is running on bolt://localhost:7687"
        )

    logger.info("Nexora startup complete. API ready.")
    yield

    # ── Shutdown ──────────────────────────────────────────────────────────────
    logger.info("Nexora shutting down — closing Neo4j driver...")
    neo4j_client.close()
    logger.info("Shutdown complete.")


# ─── Application Factory ──────────────────────────────────────────────────────
app = FastAPI(
    title="Nexora Fraud Detection Platform",
    description=(
        "Enterprise-grade AI-powered fraud detection system with real-time transaction "
        "monitoring, graph intelligence, machine learning risk scoring, and case management."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ─── CORS Middleware ──────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(AuditLoggingMiddleware)

# ─── Route Registration ───────────────────────────────────────────────────────
app.include_router(auth_router)
app.include_router(health_router)
app.include_router(fraud_router)
app.include_router(transaction_router)
app.include_router(case_router)
app.include_router(risk_score_router)
app.include_router(dashboard_router)
app.include_router(investigation_log_router)
app.include_router(alert_router)
app.include_router(notification_router)
app.include_router(reports_router)
app.include_router(graph_router)
app.include_router(aml_router)
app.include_router(feedback_router)
app.include_router(model_router)
app.include_router(audit_router)


# ─── Root Endpoint ────────────────────────────────────────────────────────────
@app.get("/", tags=["Root"])
def root():
    """Platform root endpoint — returns application metadata."""
    return {
        "application": "Nexora",
        "description": "AI-Powered Fraud Detection Platform",
        "status": "running",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "graph_health": "/graph/health",
    }