from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.models.transaction import Transaction
from app.models.risk_score import RiskScore
from app.models.case import Case


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get("/summary")
def dashboard_summary(
    db: Session = Depends(get_db),
):

    total_transactions = (
        db.query(Transaction)
        .count()
    )

    flagged_transactions = (
        db.query(RiskScore)
        .filter(
            RiskScore.is_flagged == True
        )
        .count()
    )

    open_cases = (
        db.query(Case)
        .filter(
            Case.status == "OPEN"
        )
        .count()
    )

    high_priority_cases = (
        db.query(Case)
        .filter(
            Case.priority.in_(
                ["HIGH", "CRITICAL"]
            )
        )
        .count()
    )

    return {
        "total_transactions": total_transactions,
        "flagged_transactions": flagged_transactions,
        "open_cases": open_cases,
        "high_priority_cases": high_priority_cases,
    }