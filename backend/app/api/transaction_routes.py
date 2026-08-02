# backend/app/api/transaction_routes.py

import uuid

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.models.transaction import Transaction
from app.models.risk_score import RiskScore
from app.models.case import Case
from app.models.alert import Alert

from app.schemas.transaction_schema import (
    TransactionCreate,
)

from app.services.risk_service import risk_scoring_service
from app.features.feature_pipeline import (
    build_feature_vector,
)

from app.ml.explainability.shap_explainer import (
    explain_features,
)

from app.graph.graph_builder import (
    sync_transaction_to_graph,
)

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
)


# ==========================================
# CREATE TRANSACTION
# ==========================================
@router.post("/")
def create_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks(),
):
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

    hybrid_result = risk_scoring_service.calculate_hybrid_score(
        db,
        transaction,
    )

    risk = RiskScore(
        risk_score_id=str(uuid.uuid4()),
        transaction_id=transaction.transaction_id,
        rule_score=hybrid_result["rule_score"],
        ml_score=hybrid_result["ml_score"],
        graph_score=hybrid_result.get("graph_score", 0.0),
        unified_risk_score=hybrid_result["unified_risk_score"],
        risk_level=hybrid_result["risk_level"],
        is_flagged=hybrid_result["risk_level"]
        in ["HIGH", "CRITICAL"],
    )

    db.add(risk)
    db.commit()
    db.refresh(risk)

    created_case = None
    hybrid_risk_level = hybrid_result["risk_level"]

    if hybrid_risk_level in [
        "HIGH",
        "CRITICAL",
    ]:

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
            message=f"{hybrid_risk_level} risk transaction detected (Hybrid-driven)",
            status="OPEN",
        )

        db.add(alert)
        db.commit()

    # Enqueue Neo4j Graph Synchronization as a non-blocking background task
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

    return {
        "transaction_id": transaction.transaction_id,
        "fraud_assessment": hybrid_result,
        "case_created": created_case is not None,
        "case_id": (
            created_case.case_id
            if created_case
            else None
        ),
    }


# ==========================================
# GET ALL TRANSACTIONS
# ==========================================
@router.get("/")
def get_transactions(
    db: Session = Depends(get_db),
):
    transactions = db.query(Transaction).all()

    return [
        {
            "transaction_id": t.transaction_id,
            "customer_id": t.customer_id,
            "account_id": t.account_id,
            "amount": t.amount,
            "transaction_type": t.transaction_type,
            "status": t.status,
        }
        for t in transactions
    ]


# ==========================================
# SEARCH TRANSACTIONS
# ==========================================
@router.get("/search")
def search_transactions(
    q: str,
    db: Session = Depends(get_db),
):
    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.transaction_id.ilike(f"%{q}%")
        )
        .all()
    )

    return [
        {
            "transaction_id": t.transaction_id,
            "customer_id": t.customer_id,
            "account_id": t.account_id,
            "amount": t.amount,
            "transaction_type": t.transaction_type,
            "status": t.status,
        }
        for t in transactions
    ]


# ==========================================
# GET ONE TRANSACTION
# ==========================================
# ==========================================
# GET ONE TRANSACTION
# ==========================================
@router.get("/{transaction_id}")
def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db),
):
    transaction = (
        db.query(Transaction)
        .filter(
            Transaction.transaction_id == transaction_id
        )
        .first()
    )

    if not transaction:
        return {
            "message": "Transaction not found"
        }

    risk_score = (
        db.query(RiskScore)
        .filter(
            RiskScore.transaction_id == transaction_id
        )
        .first()
    )

    case = (
        db.query(Case)
        .filter(
            Case.transaction_id == transaction_id
        )
        .first()
    )

    alert = (
        db.query(Alert)
        .filter(
            Alert.transaction_id == transaction_id
        )
        .first()
    )

    return {
        "transaction_id": transaction.transaction_id,
        "customer_id": transaction.customer_id,
        "account_id": transaction.account_id,
        "amount": transaction.amount,
        "transaction_type": transaction.transaction_type,
        "status": transaction.status,

        "risk_score": {
            "rule_score": risk_score.rule_score,
            "ml_score": risk_score.ml_score,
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
        }
        if case
        else None,

        "related_alert": {
            "alert_id": alert.alert_id,
            "risk_level": alert.risk_level,
            "status": alert.status,
        }
        if alert
        else None,
    }


@router.get("/{transaction_id}/explanation")
def get_transaction_explanation(
    transaction_id: str,
    db: Session = Depends(get_db),
):
    transaction = (
        db.query(Transaction)
        .filter(
            Transaction.transaction_id
            == transaction_id
        )
        .first()
    )

    if not transaction:
        return {
            "message": "Transaction not found"
        }

    features = build_feature_vector(
        db,
        transaction,
    )

    explanation = explain_features(
        features
    )

    return {
        "transaction_id": transaction_id,
        **explanation,
    }