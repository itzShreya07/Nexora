# backend/app/api/fraud_routes.py

import logging
import uuid
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.database import get_db
from app.models.transaction import Transaction
from app.models.risk_score import RiskScore
from app.models.case import Case
from app.models.alert import Alert
from app.services.risk_service import risk_scoring_service

logger = logging.getLogger("app.api.fraud_routes")

router = APIRouter(
    prefix="/fraud",
    tags=["Fraud Detection"],
)


class FraudPredictRequest(BaseModel):
    transaction_id: str
    customer_id: str
    account_id: str
    amount: float
    transaction_type: str
    beneficiary_account: Optional[str] = None
    merchant_id: Optional[str] = None
    city: str
    state: str
    device_id: str
    ip_address: str
    channel: str
    is_international: bool = False


@router.post("/predict")
def predict_fraud(
    payload: FraudPredictRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Runs a full 3-layer hybrid fraud assessment (Rules + ML + Graph) on a
    transaction payload without persisting it. Returns risk score, risk level,
    ML probability, and graph score with reasons.
    """
    # Build a transient Transaction object for scoring (not persisted)
    transaction = Transaction(
        transaction_id=payload.transaction_id,
        customer_id=payload.customer_id,
        account_id=payload.account_id,
        amount=payload.amount,
        transaction_type=payload.transaction_type,
        beneficiary_account=payload.beneficiary_account or "",
        merchant_id=payload.merchant_id,
        city=payload.city,
        state=payload.state,
        device_id=payload.device_id,
        ip_address=payload.ip_address,
        channel=payload.channel,
        is_international=payload.is_international,
    )

    try:
        result = risk_scoring_service.calculate_hybrid_score(db, transaction)
        return {
            "transaction_id": payload.transaction_id,
            "fraud_assessment": result,
        }
    except Exception as e:
        logger.error(f"Fraud prediction failed for transaction {payload.transaction_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Fraud assessment failed: {str(e)}",
        )


@router.get("/score/{transaction_id}")
def get_fraud_score(
    transaction_id: str,
    db: Session = Depends(get_db),
):
    """
    Retrieves the stored fraud risk score for an existing transaction.
    Returns 404 if transaction or risk score is not found.
    """
    transaction = (
        db.query(Transaction)
        .filter(Transaction.transaction_id == transaction_id)
        .first()
    )

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaction '{transaction_id}' not found.",
        )

    risk_score = (
        db.query(RiskScore)
        .filter(RiskScore.transaction_id == transaction_id)
        .first()
    )

    if not risk_score:
        # Re-score on demand if risk score is missing
        try:
            result = risk_scoring_service.calculate_hybrid_score(db, transaction)
            return {
                "transaction_id": transaction_id,
                "fraud_assessment": result,
                "source": "live_recalculation",
            }
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Risk rescoring failed: {str(e)}",
            )

    return {
        "transaction_id": transaction_id,
        "fraud_assessment": {
            "rule_score": risk_score.rule_score,
            "ml_score": risk_score.ml_score,
            "graph_score": risk_score.graph_score,
            "unified_risk_score": risk_score.unified_risk_score,
            "risk_level": risk_score.risk_level,
            "is_flagged": risk_score.is_flagged,
        },
        "source": "stored",
    }


@router.get("/flagged")
def get_flagged_transactions(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 50,
):
    """
    Returns a paginated list of all flagged high-risk transactions.
    """
    flagged = (
        db.query(RiskScore)
        .filter(RiskScore.is_flagged == True)  # noqa: E712
        .order_by(RiskScore.unified_risk_score.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    total = db.query(RiskScore).filter(RiskScore.is_flagged == True).count()  # noqa: E712

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "flagged_transactions": [
            {
                "transaction_id": r.transaction_id,
                "unified_risk_score": r.unified_risk_score,
                "risk_level": r.risk_level,
                "rule_score": r.rule_score,
                "ml_score": r.ml_score,
                "graph_score": r.graph_score,
            }
            for r in flagged
        ],
    }


@router.get("/summary")
def get_fraud_summary(db: Session = Depends(get_db)):
    """
    Returns overall fraud detection statistics.
    """
    total_scores = db.query(RiskScore).count()
    flagged = db.query(RiskScore).filter(RiskScore.is_flagged == True).count()  # noqa: E712
    critical = db.query(RiskScore).filter(RiskScore.risk_level == "CRITICAL").count()
    high = db.query(RiskScore).filter(RiskScore.risk_level == "HIGH").count()
    medium = db.query(RiskScore).filter(RiskScore.risk_level == "MEDIUM").count()
    low = db.query(RiskScore).filter(RiskScore.risk_level == "LOW").count()

    return {
        "total_scored_transactions": total_scores,
        "flagged_transactions": flagged,
        "flagged_rate": round(flagged / total_scores * 100, 2) if total_scores > 0 else 0.0,
        "risk_distribution": {
            "CRITICAL": critical,
            "HIGH": high,
            "MEDIUM": medium,
            "LOW": low,
        },
    }


@router.get("/test")
def test_prediction():
    """
    Tests the ML model with a sample transaction from the preprocessed dataset.
    Returns prediction result and fraud probability.
    """
    try:
        from app.ml.training.preprocessing import preprocess_data
        from app.ml.inference.predictor import predictor

        (X_train, X_test, y_train, y_test) = preprocess_data()
        sample = X_test.iloc[[0]]
        result = predictor.predict(sample)
        return result
    except Exception as e:
        logger.error(f"Test prediction failed: {e}")
        return {
            "prediction": 0,
            "fraud_probability": 0.0,
            "error": str(e),
            "message": "ML model test failed. Model may not be trained yet.",
        }