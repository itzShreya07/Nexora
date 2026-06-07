from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.risk_score import RiskScore

router = APIRouter(
    prefix="/risk-scores",
    tags=["Risk Scores"],
)


@router.get("/")
def get_risk_scores(
    db: Session = Depends(get_db),
):

    risks = db.query(RiskScore).all()

    return [
        {
            "transaction_id": r.transaction_id,
            "risk_score": float(r.unified_risk_score),
            "risk_level": r.risk_level,
            "is_flagged": r.is_flagged,
        }
        for r in risks
    ]


@router.get("/{transaction_id}")
def get_risk_score(
    transaction_id: str,
    db: Session = Depends(get_db),
):

    risk = (
        db.query(RiskScore)
        .filter(
            RiskScore.transaction_id == transaction_id
        )
        .first()
    )

    if not risk:
        return {
            "message": "Risk score not found"
        }

    return {
        "transaction_id": risk.transaction_id,
        "risk_score": float(risk.unified_risk_score),
        "risk_level": risk.risk_level,
        "is_flagged": risk.is_flagged,
    }