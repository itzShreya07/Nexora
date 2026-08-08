# backend/app/api/alert_routes.py

import uuid
import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.alert import Alert
from app.schemas.alert_schema import AlertCreate, AlertUpdate

logger = logging.getLogger("app.api.alert_routes")

router = APIRouter(
    prefix="/alerts",
    tags=["Alerts"],
)


# ==========================================
# GET ALL ALERTS  (with pagination)
# NOTE: Specific collection paths MUST come before /{alert_id}
# ==========================================
@router.get("/")
def get_alerts(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    status: str | None = Query(None, description="Filter by status: OPEN, ACKNOWLEDGED, RESOLVED"),
    risk_level: str | None = Query(None, description="Filter by risk level: LOW, MEDIUM, HIGH, CRITICAL"),
):
    """
    Returns paginated list of all alerts with optional filters.
    """
    query = db.query(Alert)

    if status:
        query = query.filter(Alert.status == status.upper())
    if risk_level:
        query = query.filter(Alert.risk_level == risk_level.upper())

    total = query.count()
    alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "alerts": [
            {
                "alert_id": a.alert_id,
                "transaction_id": a.transaction_id,
                "risk_level": a.risk_level,
                "message": a.message,
                "status": a.status,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in alerts
        ],
    }


# ==========================================
# GET OPEN ALERTS — MUST be before /{alert_id}
# ==========================================
@router.get("/open/list")
def get_open_alerts(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    """
    Returns paginated list of all open alerts.
    """
    query = db.query(Alert).filter(Alert.status == "OPEN")
    total = query.count()
    alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "alerts": [
            {
                "alert_id": a.alert_id,
                "transaction_id": a.transaction_id,
                "risk_level": a.risk_level,
                "message": a.message,
                "status": a.status,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in alerts
        ],
    }


# ==========================================
# GET ALERT SUMMARY
# ==========================================
@router.get("/summary/stats")
def get_alert_summary(db: Session = Depends(get_db)):
    """
    Returns aggregated alert statistics by status and risk level.
    """
    total = db.query(Alert).count()
    open_count = db.query(Alert).filter(Alert.status == "OPEN").count()
    acknowledged = db.query(Alert).filter(Alert.status == "ACKNOWLEDGED").count()
    resolved = db.query(Alert).filter(Alert.status == "RESOLVED").count()
    critical = db.query(Alert).filter(Alert.risk_level == "CRITICAL").count()
    high = db.query(Alert).filter(Alert.risk_level == "HIGH").count()

    return {
        "total_alerts": total,
        "by_status": {
            "OPEN": open_count,
            "ACKNOWLEDGED": acknowledged,
            "RESOLVED": resolved,
        },
        "by_risk_level": {
            "CRITICAL": critical,
            "HIGH": high,
        },
    }


# ==========================================
# CREATE ALERT
# ==========================================
@router.post("/")
def create_alert(
    payload: AlertCreate,
    db: Session = Depends(get_db),
):
    """
    Creates a new fraud alert.
    """
    alert = Alert(
        alert_id=str(uuid.uuid4()),
        transaction_id=payload.transaction_id,
        risk_level=payload.risk_level,
        message=payload.message,
    )

    db.add(alert)
    db.commit()
    db.refresh(alert)

    logger.info(f"Alert created: {alert.alert_id} for transaction {payload.transaction_id}")

    return {
        "alert_id": alert.alert_id,
        "transaction_id": alert.transaction_id,
        "risk_level": alert.risk_level,
        "message": alert.message,
        "status": alert.status,
        "created_at": alert.created_at.isoformat() if alert.created_at else None,
    }


# ==========================================
# GET ALERT BY ID  — MUST be after all fixed paths
# ==========================================
@router.get("/{alert_id}")
def get_alert(
    alert_id: str,
    db: Session = Depends(get_db),
):
    """
    Returns a single alert by ID.
    """
    alert = (
        db.query(Alert)
        .filter(Alert.alert_id == alert_id)
        .first()
    )

    if not alert:
        raise HTTPException(
            status_code=404,
            detail=f"Alert with ID '{alert_id}' not found.",
        )

    return {
        "alert_id": alert.alert_id,
        "transaction_id": alert.transaction_id,
        "risk_level": alert.risk_level,
        "message": alert.message,
        "status": alert.status,
        "created_at": alert.created_at.isoformat() if alert.created_at else None,
    }


# ==========================================
# UPDATE ALERT STATUS
# ==========================================
@router.patch("/{alert_id}")
def update_alert(
    alert_id: str,
    payload: AlertUpdate,
    db: Session = Depends(get_db),
):
    """
    Updates an alert status (OPEN → ACKNOWLEDGED → RESOLVED).
    """
    alert = (
        db.query(Alert)
        .filter(Alert.alert_id == alert_id)
        .first()
    )

    if not alert:
        raise HTTPException(
            status_code=404,
            detail=f"Alert with ID '{alert_id}' not found.",
        )

    valid_statuses = ["OPEN", "ACKNOWLEDGED", "RESOLVED"]
    if payload.status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status '{payload.status}'. Must be one of: {valid_statuses}",
        )

    old_status = alert.status
    alert.status = payload.status
    db.commit()
    db.refresh(alert)

    logger.info(f"Alert {alert_id} status: {old_status} → {alert.status}")

    return {
        "alert_id": alert.alert_id,
        "transaction_id": alert.transaction_id,
        "risk_level": alert.risk_level,
        "message": alert.message,
        "status": alert.status,
        "created_at": alert.created_at.isoformat() if alert.created_at else None,
    }