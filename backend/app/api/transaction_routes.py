# backend/app/api/transaction_routes.py

import uuid
import logging
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.models.transaction import Transaction
from app.models.risk_score import RiskScore
from app.models.case import Case
from app.models.alert import Alert

from app.schemas.transaction_schema import TransactionCreate

from app.services.risk_service import risk_scoring_service
from app.features.feature_pipeline import build_feature_vector

from app.ml.explainability.shap_explainer import explain_features

from app.graph.graph_builder import sync_transaction_to_graph

logger = logging.getLogger("app.api.transaction_routes")

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
)


def _serialize_transaction(t: Transaction) -> dict:
    """Serialize a Transaction ORM object to a JSON-safe dict."""
    return {
        "transaction_id": t.transaction_id,
        "customer_id": t.customer_id,
        "account_id": t.account_id,
        "amount": float(t.amount),
        "transaction_type": t.transaction_type,
        "beneficiary_account": t.beneficiary_account,
        "merchant_id": t.merchant_id,
        "city": t.city,
        "state": t.state,
        "device_id": t.device_id,
        "ip_address": t.ip_address,
        "channel": t.channel,
        "status": t.status,
        "is_international": t.is_international,
        "created_at": t.created_at.isoformat() if t.created_at else None,
    }


# ==========================================
# CREATE TRANSACTION
# ==========================================
@router.post("/")
def create_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = None,
):
    """
    Creates a new transaction, runs hybrid fraud scoring (Rules + ML + Graph),
    auto-creates a Case and Alert for HIGH/CRITICAL transactions, and enqueues
    Neo4j graph synchronization as a background task.
    """
    # Check for duplicate transaction ID
    existing = db.query(Transaction).filter(
        Transaction.transaction_id == payload.transaction_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"Transaction with ID '{payload.transaction_id}' already exists.",
        )

    transaction = Transaction(
        transaction_id=payload.transaction_id,
        customer_id=payload.customer_id,
        account_id=payload.account_id,
        amount=payload.amount,
        transaction_type=payload.transaction_type,
        beneficiary_account=payload.beneficiary_account,
        merchant_id=payload.merchant_id,
        city=payload.city,
        state=payload.state,
        device_id=payload.device_id,
        ip_address=payload.ip_address,
        channel=payload.channel,
        is_international=payload.is_international,
    )

    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    # Run Hybrid Risk Scoring
    hybrid_result = risk_scoring_service.calculate_hybrid_score(db, transaction)

    risk = RiskScore(
        risk_score_id=str(uuid.uuid4()),
        transaction_id=transaction.transaction_id,
        rule_score=hybrid_result["rule_score"],
        ml_score=hybrid_result["ml_score"],
        graph_score=hybrid_result.get("graph_score", 0.0),
        unified_risk_score=hybrid_result["unified_risk_score"],
        risk_level=hybrid_result["risk_level"],
        is_flagged=hybrid_result["risk_level"] in ["HIGH", "CRITICAL"],
    )

    db.add(risk)
    db.commit()
    db.refresh(risk)

    created_case = None
    hybrid_risk_level = hybrid_result["risk_level"]

    # Auto-create Case and Alert for HIGH/CRITICAL
    if hybrid_risk_level in ["HIGH", "CRITICAL"]:
        created_case = Case(
            case_id=str(uuid.uuid4()),
            transaction_id=transaction.transaction_id,
            risk_score_id=risk.risk_score_id,
            priority=hybrid_risk_level,
            status="OPEN",
        )

        db.add(created_case)
        db.commit()
        db.refresh(created_case)

        alert = Alert(
            alert_id=str(uuid.uuid4()),
            transaction_id=transaction.transaction_id,
            risk_level=hybrid_risk_level,
            message=f"{hybrid_risk_level} risk transaction detected (Hybrid fraud scoring)",
            status="OPEN",
        )

        db.add(alert)
        db.commit()

    # Enqueue Neo4j Graph Synchronization as non-blocking background task
    if background_tasks is not None:
        background_tasks.add_task(
            sync_transaction_to_graph,
            {
                "transaction_id": transaction.transaction_id,
                "customer_id": transaction.customer_id,
                "account_id": transaction.account_id,
                "amount": float(transaction.amount),
                "transaction_type": transaction.transaction_type,
                "beneficiary_account": transaction.beneficiary_account,
                "merchant_id": transaction.merchant_id,
                "city": transaction.city,
                "state": transaction.state,
                "device_id": transaction.device_id,
                "ip_address": transaction.ip_address,
                "channel": transaction.channel,
                "status": transaction.status,
                "is_international": transaction.is_international,
                "created_at": (
                    transaction.created_at.isoformat()
                    if transaction.created_at
                    else None
                ),
            },
        )

    logger.info(
        f"Transaction {transaction.transaction_id} created | "
        f"Risk: {hybrid_risk_level} ({hybrid_result['unified_risk_score']:.1f}) | "
        f"Case: {created_case.case_id if created_case else 'None'}"
    )

    return {
        "transaction_id": transaction.transaction_id,
        "fraud_assessment": hybrid_result,
        "case_created": created_case is not None,
        "case_id": created_case.case_id if created_case else None,
    }


# ==========================================
# SEARCH TRANSACTIONS — MUST be before /{transaction_id}
# ==========================================
@router.get("/search")
def search_transactions(
    q: str = Query(..., min_length=1, description="Search query for transaction ID"),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    """
    Searches transactions by transaction_id with pagination.
    """
    query = db.query(Transaction).filter(
        Transaction.transaction_id.ilike(f"%{q}%")
    )
    total = query.count()
    transactions = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "query": q,
        "results": [_serialize_transaction(t) for t in transactions],
    }


# ==========================================
# GET ALL TRANSACTIONS (paginated)
# ==========================================
@router.get("/")
def get_transactions(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    transaction_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    is_flagged: Optional[bool] = Query(None, description="Filter flagged transactions only"),
):
    """
    Returns a paginated list of all transactions with optional filters.
    """
    query = db.query(Transaction)

    if transaction_type:
        query = query.filter(Transaction.transaction_type == transaction_type.upper())
    if status:
        query = query.filter(Transaction.status == status.upper())

    # Filter by flagged (join with RiskScore)
    if is_flagged is not None:
        query = query.join(
            RiskScore,
            Transaction.transaction_id == RiskScore.transaction_id,
            isouter=True,
        ).filter(RiskScore.is_flagged == is_flagged)

    total = query.count()
    transactions = query.order_by(Transaction.created_at.desc()).offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "transactions": [_serialize_transaction(t) for t in transactions],
    }


# ==========================================
# GET ONE TRANSACTION — MUST be after fixed paths
# ==========================================
@router.get("/{transaction_id}")
def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db),
):
    """
    Returns full transaction detail including risk score, related case, and alert.
    """
    transaction = (
        db.query(Transaction)
        .filter(Transaction.transaction_id == transaction_id)
        .first()
    )

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail=f"Transaction with ID '{transaction_id}' not found.",
        )

    risk_score = (
        db.query(RiskScore)
        .filter(RiskScore.transaction_id == transaction_id)
        .first()
    )

    case = (
        db.query(Case)
        .filter(Case.transaction_id == transaction_id)
        .first()
    )

    alert = (
        db.query(Alert)
        .filter(Alert.transaction_id == transaction_id)
        .first()
    )

    return {
        **_serialize_transaction(transaction),

        "risk_score": {
            "risk_score_id": risk_score.risk_score_id,
            "rule_score": risk_score.rule_score,
            "ml_score": risk_score.ml_score,
            "graph_score": risk_score.graph_score,
            "unified_risk_score": risk_score.unified_risk_score,
            "risk_level": risk_score.risk_level,
            "is_flagged": risk_score.is_flagged,
        }
        if risk_score
        else None,

        "related_case": {
            "case_id": case.case_id,
            "status": case.status,
            "priority": case.priority,
            "assigned_to": case.assigned_to,
        }
        if case
        else None,

        "related_alert": {
            "alert_id": alert.alert_id,
            "risk_level": alert.risk_level,
            "status": alert.status,
            "message": alert.message,
        }
        if alert
        else None,
    }


# ==========================================
# GET TRANSACTION EXPLANATION (SHAP)
# ==========================================
@router.get("/{transaction_id}/explanation")
def get_transaction_explanation(
    transaction_id: str,
    db: Session = Depends(get_db),
):
    """
    Returns ML feature explanation (SHAP values) for a transaction.
    """
    transaction = (
        db.query(Transaction)
        .filter(Transaction.transaction_id == transaction_id)
        .first()
    )

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail=f"Transaction with ID '{transaction_id}' not found.",
        )

    try:
        features = build_feature_vector(db, transaction)
        explanation = explain_features(features)
        return {
            "transaction_id": transaction_id,
            **explanation,
        }
    except Exception as e:
        logger.error(f"Explanation failed for {transaction_id}: {e}")
        return {
            "transaction_id": transaction_id,
            "error": str(e),
            "message": "Explanation generation failed. ML model may not be trained.",
        }