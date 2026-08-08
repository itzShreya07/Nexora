# backend/app/api/health_routes.py

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.database import get_db
from app.graph.neo4j_client import neo4j_client

logger = logging.getLogger("app.api.health_routes")

router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get("/")
def health_check():
    """
    Basic health check — returns platform status.
    """
    return {
        "status": "healthy",
        "application": "Nexora Fraud Detection Platform",
        "version": "1.0.0",
    }


@router.get("/db")
def database_health(db: Session = Depends(get_db)):
    """
    PostgreSQL connectivity health check.
    """
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "database": "postgresql",
            "connected": True,
        }
    except Exception as e:
        logger.error(f"PostgreSQL health check failed: {e}")
        return {
            "status": "unhealthy",
            "database": "postgresql",
            "connected": False,
            "error": str(e),
        }


@router.get("/graph")
def graph_health():
    """
    Neo4j connectivity health check.
    """
    connected = neo4j_client.verify_connectivity()
    return {
        "status": "healthy" if connected else "unhealthy",
        "database": "neo4j",
        "connected": connected,
    }


@router.get("/full")
def full_health(db: Session = Depends(get_db)):
    """
    Full system health check — PostgreSQL + Neo4j.
    """
    # PostgreSQL
    pg_ok = False
    try:
        db.execute(text("SELECT 1"))
        pg_ok = True
    except Exception as e:
        logger.error(f"PostgreSQL health check failed: {e}")

    # Neo4j
    neo4j_ok = neo4j_client.verify_connectivity()

    overall = "healthy" if (pg_ok and neo4j_ok) else "degraded"

    return {
        "status": overall,
        "services": {
            "postgresql": {"connected": pg_ok, "status": "healthy" if pg_ok else "unhealthy"},
            "neo4j": {"connected": neo4j_ok, "status": "healthy" if neo4j_ok else "unhealthy"},
        },
    }
