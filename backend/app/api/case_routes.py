# backend/app/api/case_routes.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.case import Case

from app.schemas.case_schema import (
    CaseResponse,
    CaseUpdate,
)

import uuid
from app.models.notification import Notification

from app.models.investigation_log import (
    InvestigationLog,
)

router = APIRouter(
    prefix="/cases",
    tags=["Cases"],
)


@router.get("/")
def get_all_cases(
    db: Session = Depends(get_db),
):
    return db.query(Case).all()


@router.get("/{case_id}")
def get_case(
    case_id: str,
    db: Session = Depends(get_db),
):

    case = (
        db.query(Case)
        .filter(
            Case.case_id == case_id
        )
        .first()
    )

    if not case:
        raise HTTPException(
            status_code=404,
            detail="Case not found",
        )

    return case


@router.patch("/{case_id}")
def update_case(
    case_id: str,
    payload: CaseUpdate,
    db: Session = Depends(get_db),
):

    case = (
        db.query(Case)
        .filter(
            Case.case_id == case_id
        )
        .first()
    )

    if not case:
        raise HTTPException(
            status_code=404,
            detail="Case not found",
        )

    # Enterprise workflow transitions
    valid_transitions = {
        "OPEN": [
            "ASSIGNED",
            "UNDER_REVIEW",
        ],
        "ASSIGNED": [
            "UNDER_REVIEW",
        ],
        "UNDER_REVIEW": [
            "ESCALATED",
            "RESOLVED",
            "FALSE_POSITIVE",
        ],
        "ESCALATED": [
            "RESOLVED",
        ],
    }

    current_status = case.status

    if current_status in valid_transitions:

        if payload.status not in valid_transitions[current_status]:

            raise HTTPException(
                status_code=400,
                detail=(
                    f"Invalid transition "
                    f"from {current_status} "
                    f"to {payload.status}"
                ),
            )

    # Update case
    case.status = payload.status
    case.assigned_to = payload.assigned_to

    # Auto-create investigation log
    log = InvestigationLog(
        log_id=str(uuid.uuid4()),
        case_id=case.case_id,
        investigator=payload.assigned_to or "SYSTEM",
        action=payload.status,
        notes=payload.comments or "Status updated",
    )

    db.add(log)
    notification = None

    if payload.status == "RESOLVED":
        notification = Notification(
            notification_id=str(uuid.uuid4()),
            notification_type="CASE",
            recipient="fraud-team@nexora.com",
            message=f"Case {case.case_id} resolved.",
            status="PENDING",
        )

    if notification is not None:
        db.add(notification)

    db.commit()
    db.refresh(case)

    return case