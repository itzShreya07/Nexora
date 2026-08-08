# backend/app/api/case_routes.py

import uuid
import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.case import Case
from app.models.investigation_log import InvestigationLog
from app.models.notification import Notification
from app.schemas.case_schema import CaseUpdate

logger = logging.getLogger("app.api.case_routes")

router = APIRouter(
    prefix="/cases",
    tags=["Cases"],
)


def _serialize_case(case: Case) -> dict:
    """Serialize a Case ORM object to a JSON-safe dict."""
    return {
        "case_id": case.case_id,
        "transaction_id": case.transaction_id,
        "risk_score_id": case.risk_score_id,
        "status": case.status,
        "priority": case.priority,
        "assigned_to": case.assigned_to,
        "created_at": case.created_at.isoformat() if case.created_at else None,
    }


# ==========================================
# GET ALL CASES (with pagination + filters)
# ==========================================
@router.get("/")
def get_all_cases(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    status: Optional[str] = Query(None, description="Filter by status"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    assigned_to: Optional[str] = Query(None, description="Filter by assignee"),
):
    """
    Returns a paginated list of investigation cases with optional filters.
    """
    query = db.query(Case)

    if status:
        query = query.filter(Case.status == status.upper())
    if priority:
        query = query.filter(Case.priority == priority.upper())
    if assigned_to:
        query = query.filter(Case.assigned_to == assigned_to)

    total = query.count()
    cases = query.order_by(Case.created_at.desc()).offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "cases": [_serialize_case(c) for c in cases],
    }


# ==========================================
# GET CASE SUMMARY STATS
# ==========================================
@router.get("/summary/stats")
def get_case_stats(db: Session = Depends(get_db)):
    """
    Returns aggregated case counts by status and priority.
    """
    total = db.query(Case).count()
    open_count = db.query(Case).filter(Case.status == "OPEN").count()
    resolved = db.query(Case).filter(Case.status == "RESOLVED").count()
    escalated = db.query(Case).filter(Case.status == "ESCALATED").count()
    critical = db.query(Case).filter(Case.priority == "CRITICAL").count()
    high = db.query(Case).filter(Case.priority == "HIGH").count()

    return {
        "total_cases": total,
        "by_status": {
            "OPEN": open_count,
            "RESOLVED": resolved,
            "ESCALATED": escalated,
        },
        "by_priority": {
            "CRITICAL": critical,
            "HIGH": high,
        },
    }


# ==========================================
# GET ONE CASE — MUST be after fixed paths
# ==========================================
@router.get("/{case_id}")
def get_case(
    case_id: str,
    db: Session = Depends(get_db),
):
    """
    Returns a single case by ID with its investigation timeline.
    """
    case = (
        db.query(Case)
        .filter(Case.case_id == case_id)
        .first()
    )

    if not case:
        raise HTTPException(
            status_code=404,
            detail=f"Case with ID '{case_id}' not found.",
        )

    # Load investigation logs for timeline
    logs = (
        db.query(InvestigationLog)
        .filter(InvestigationLog.case_id == case_id)
        .order_by(InvestigationLog.created_at.asc())
        .all()
    )

    return {
        **_serialize_case(case),
        "timeline": [
            {
                "log_id": log.log_id,
                "investigator": log.investigator,
                "action": log.action,
                "notes": log.notes,
                "created_at": log.created_at.isoformat() if log.created_at else None,
            }
            for log in logs
        ],
    }


# ==========================================
# UPDATE CASE STATUS + ASSIGNMENT
# ==========================================
@router.patch("/{case_id}")
def update_case(
    case_id: str,
    payload: CaseUpdate,
    db: Session = Depends(get_db),
):
    """
    Updates case status and/or assignment. Enforces valid workflow transitions.
    
    Valid transitions:
    OPEN → ASSIGNED, UNDER_REVIEW
    ASSIGNED → UNDER_REVIEW
    UNDER_REVIEW → ESCALATED, RESOLVED, FALSE_POSITIVE
    ESCALATED → RESOLVED
    """
    case = (
        db.query(Case)
        .filter(Case.case_id == case_id)
        .first()
    )

    if not case:
        raise HTTPException(
            status_code=404,
            detail=f"Case with ID '{case_id}' not found.",
        )

    valid_transitions = {
        "OPEN": ["ASSIGNED", "UNDER_REVIEW"],
        "ASSIGNED": ["UNDER_REVIEW"],
        "UNDER_REVIEW": ["ESCALATED", "RESOLVED", "FALSE_POSITIVE"],
        "ESCALATED": ["RESOLVED"],
        "RESOLVED": [],
        "FALSE_POSITIVE": [],
    }

    current_status = case.status
    new_status = payload.status.upper()

    allowed = valid_transitions.get(current_status, [])
    if new_status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Invalid status transition from '{current_status}' to '{new_status}'. "
                f"Allowed: {allowed if allowed else 'No further transitions allowed.'}"
            ),
        )

    # Apply changes
    case.status = new_status
    if payload.assigned_to:
        case.assigned_to = payload.assigned_to

    # Create investigation log entry
    log = InvestigationLog(
        log_id=str(uuid.uuid4()),
        case_id=case.case_id,
        investigator=payload.assigned_to or case.assigned_to or "SYSTEM",
        action=new_status,
        notes=payload.comments or f"Status updated to {new_status}",
    )
    db.add(log)

    # Send notification on resolution
    if new_status == "RESOLVED":
        notification = Notification(
            notification_id=str(uuid.uuid4()),
            notification_type="CASE",
            recipient="fraud-team@nexora.com",
            message=f"Case {case.case_id} has been resolved.",
            status="PENDING",
        )
        db.add(notification)

    db.commit()
    db.refresh(case)

    logger.info(f"Case {case_id}: {current_status} → {new_status} (by {log.investigator})")

    return _serialize_case(case)