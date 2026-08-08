# backend/app/services/fraud_service.py

import logging
import uuid
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.risk_score import RiskScore
from app.models.case import Case
from app.models.alert import Alert
from app.services.risk_service import risk_scoring_service

logger = logging.getLogger("app.services.fraud_service")


class FraudService:
    """
    Service layer for fraud detection lifecycle management.
    Orchestrates scoring, case creation, and alert generation.
    """

    def score_transaction(
        self,
        db: Session,
        transaction: Transaction,
    ) -> Dict[str, Any]:
        """
        Runs full hybrid fraud scoring (Rules + ML + Graph) on a Transaction ORM object.
        Persists a RiskScore and auto-creates Case/Alert for HIGH/CRITICAL results.
        
        Returns the full fraud assessment result dict.
        """
        # 1. Hybrid risk scoring
        hybrid_result = risk_scoring_service.calculate_hybrid_score(db, transaction)
        risk_level = hybrid_result["risk_level"]

        # 2. Persist RiskScore
        risk = RiskScore(
            risk_score_id=str(uuid.uuid4()),
            transaction_id=transaction.transaction_id,
            rule_score=hybrid_result["rule_score"],
            ml_score=hybrid_result["ml_score"],
            graph_score=hybrid_result.get("graph_score", 0.0),
            unified_risk_score=hybrid_result["unified_risk_score"],
            risk_level=risk_level,
            is_flagged=risk_level in ["HIGH", "CRITICAL"],
        )
        db.add(risk)
        db.commit()
        db.refresh(risk)

        created_case = None
        created_alert = None

        # 3. Auto-create Case + Alert for HIGH/CRITICAL
        if risk_level in ["HIGH", "CRITICAL"]:
            created_case = Case(
                case_id=str(uuid.uuid4()),
                transaction_id=transaction.transaction_id,
                risk_score_id=risk.risk_score_id,
                priority=risk_level,
                status="OPEN",
            )
            db.add(created_case)
            db.commit()
            db.refresh(created_case)

            created_alert = Alert(
                alert_id=str(uuid.uuid4()),
                transaction_id=transaction.transaction_id,
                risk_level=risk_level,
                message=f"{risk_level} risk transaction detected | Score: {hybrid_result['unified_risk_score']:.1f}",
                status="OPEN",
            )
            db.add(created_alert)
            db.commit()

        logger.info(
            f"Fraud scored: {transaction.transaction_id} → {risk_level} "
            f"({hybrid_result['unified_risk_score']:.1f}) | "
            f"Case: {created_case.case_id if created_case else 'None'}"
        )

        return {
            **hybrid_result,
            "risk_score_id": risk.risk_score_id,
            "case_created": created_case is not None,
            "case_id": created_case.case_id if created_case else None,
            "alert_id": created_alert.alert_id if created_alert else None,
        }

    def get_fraud_statistics(self, db: Session) -> Dict[str, Any]:
        """
        Returns aggregated fraud detection statistics.
        """
        total = db.query(RiskScore).count()
        flagged = db.query(RiskScore).filter(RiskScore.is_flagged == True).count()  # noqa: E712
        critical = db.query(RiskScore).filter(RiskScore.risk_level == "CRITICAL").count()
        high = db.query(RiskScore).filter(RiskScore.risk_level == "HIGH").count()
        medium = db.query(RiskScore).filter(RiskScore.risk_level == "MEDIUM").count()
        low = db.query(RiskScore).filter(RiskScore.risk_level == "LOW").count()

        return {
            "total_scored": total,
            "flagged": flagged,
            "flagged_rate": round(flagged / total * 100, 2) if total > 0 else 0.0,
            "risk_distribution": {
                "CRITICAL": critical,
                "HIGH": high,
                "MEDIUM": medium,
                "LOW": low,
            },
        }

    def get_flagged_transactions(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        Returns paginated list of all flagged high-risk transactions.
        """
        query = (
            db.query(RiskScore)
            .filter(RiskScore.is_flagged == True)  # noqa: E712
            .order_by(RiskScore.unified_risk_score.desc())
        )
        total = query.count()
        results = query.offset(skip).limit(limit).all()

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
                for r in results
            ],
        }

    def rescore_transaction(
        self,
        db: Session,
        transaction_id: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Re-runs fraud scoring for an existing transaction.
        Returns None if transaction not found.
        """
        transaction = (
            db.query(Transaction)
            .filter(Transaction.transaction_id == transaction_id)
            .first()
        )
        if not transaction:
            return None

        return risk_scoring_service.calculate_hybrid_score(db, transaction)


fraud_service = FraudService()