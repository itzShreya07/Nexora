# backend/app/api/feedback_routes.py

import uuid
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.models.feedback import Feedback
from app.models.transaction import Transaction
from app.schemas.feedback_schema import FeedbackCreate, FeedbackResponse

logger = logging.getLogger("app.api.feedback_routes")

router = APIRouter(
    prefix="/feedback",
    tags=["Feedback"],
)


@router.post("/", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
def create_feedback(
    payload: FeedbackCreate,
    db: Session = Depends(get_db),
):
    """
    Submits investigator feedback for a transaction (FRAUD, FALSE_POSITIVE, FALSE_NEGATIVE).
    """
    # Verify transaction exists
    txn = db.query(Transaction).filter(Transaction.transaction_id == payload.transaction_id).first()
    if not txn:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaction with ID '{payload.transaction_id}' not found."
        )

    # Check if feedback already submitted for this transaction
    existing = db.query(Feedback).filter(Feedback.transaction_id == payload.transaction_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Feedback already exists for transaction '{payload.transaction_id}'."
        )

    # Validate label
    valid_labels = ["FRAUD", "FALSE_POSITIVE", "FALSE_NEGATIVE"]
    label_upper = payload.label.upper()
    if label_upper not in valid_labels:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid label '{payload.label}'. Must be one of {valid_labels}."
        )

    from datetime import datetime
    feedback = Feedback(
        feedback_id=str(uuid.uuid4()),
        transaction_id=payload.transaction_id,
        investigator=payload.investigator,
        label=label_upper,
        notes=payload.notes,
        created_at=datetime.utcnow(),
    )

    db.add(feedback)
    db.commit()
    db.refresh(feedback)

    logger.info(f"Feedback {feedback.feedback_id} recorded for transaction {payload.transaction_id} by {payload.investigator}")
    return feedback


@router.get("/", response_model=List[FeedbackResponse])
def get_feedback_list(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    label: Optional[str] = Query(None, description="Filter by label"),
):
    """
    Retrieves a paginated list of submitted feedback.
    """
    query = db.query(Feedback)
    if label:
        query = query.filter(Feedback.label == label.upper())

    return query.order_by(Feedback.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/stats")
def get_feedback_stats(db: Session = Depends(get_db)):
    """
    Returns aggregated feedback statistics.
    """
    stats = db.query(
        Feedback.label,
        func.count(Feedback.feedback_id)
    ).group_by(Feedback.label).all()

    stats_dict = {
        "FRAUD": 0,
        "FALSE_POSITIVE": 0,
        "FALSE_NEGATIVE": 0,
    }
    for label, count in stats:
        if label in stats_dict:
            stats_dict[label] = count

    total = sum(stats_dict.values())

    return {
        "total_feedback": total,
        "by_label": stats_dict,
    }
