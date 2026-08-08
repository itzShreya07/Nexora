# backend/app/services/aml_service.py

import logging
from typing import Any, Dict, List
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.risk_score import RiskScore
from app.models.case import Case
from app.graph.neo4j_client import neo4j_client

logger = logging.getLogger("app.services.aml_service")


class AMLService:
    """
    Anti-Money Laundering (AML) detection service.
    
    Detects structuring, layering, integration, and smurfing patterns
    using transaction behavioral analysis and graph pattern matching.
    """

    def detect_structuring(
        self,
        db: Session,
        account_id: str,
        threshold: float = 10000.0,
        window_days: int = 7,
    ) -> Dict[str, Any]:
        """
        Detects structuring (Smurfing) — multiple transactions just below a reporting threshold.
        
        Looks for: 3+ transactions in a time window where individual amounts are just below threshold
        but cumulative sum exceeds threshold.
        """
        from datetime import datetime, timedelta
        from sqlalchemy import func

        lookback = datetime.utcnow() - timedelta(days=window_days)

        transactions = (
            db.query(Transaction)
            .filter(
                Transaction.account_id == account_id,
                Transaction.amount < threshold,
                Transaction.amount >= threshold * 0.70,  # Within 70-99% of threshold
                Transaction.created_at >= lookback,
            )
            .order_by(Transaction.created_at.desc())
            .all()
        )

        total_amount = sum(float(t.amount) for t in transactions)
        is_structuring = len(transactions) >= 3 and total_amount >= threshold

        return {
            "account_id": account_id,
            "pattern": "STRUCTURING",
            "detected": is_structuring,
            "transaction_count": len(transactions),
            "total_amount": total_amount,
            "threshold": threshold,
            "window_days": window_days,
            "transactions": [
                {
                    "transaction_id": t.transaction_id,
                    "amount": float(t.amount),
                    "created_at": t.created_at.isoformat() if t.created_at else None,
                }
                for t in transactions
            ],
        }

    def detect_layering(
        self,
        db: Session,
        account_id: str,
    ) -> Dict[str, Any]:
        """
        Detects layering patterns using Neo4j — rapid multi-hop fund transfers
        designed to obscure the origin of funds.
        """
        if not neo4j_client.verify_connectivity():
            return {
                "account_id": account_id,
                "pattern": "LAYERING",
                "detected": False,
                "message": "Neo4j unavailable — graph analysis skipped",
            }

        try:
            session = neo4j_client.get_session()
            if not session:
                return {"account_id": account_id, "pattern": "LAYERING", "detected": False}

            with session:
                # Detect 3+ hop rapid transfers within the same account's network
                cypher = """
                MATCH path = (a:Account {account_id: $account_id})-[:INITIATED|SENT_TO*3..6]->(dest:Account)
                WHERE a.account_id <> dest.account_id
                RETURN count(path) AS hop_count, collect(DISTINCT dest.account_id)[..5] AS dest_accounts
                LIMIT 1
                """
                result = session.run(cypher, account_id=account_id).single()

                hop_count = result["hop_count"] if result else 0
                dest_accounts = result["dest_accounts"] if result else []

                is_layering = hop_count >= 2

                return {
                    "account_id": account_id,
                    "pattern": "LAYERING",
                    "detected": is_layering,
                    "multi_hop_paths": hop_count,
                    "destination_accounts": dest_accounts,
                }
        except Exception as e:
            logger.warning(f"Layering detection failed for {account_id}: {e}")
            return {
                "account_id": account_id,
                "pattern": "LAYERING",
                "detected": False,
                "error": str(e),
            }

    def get_high_risk_accounts(
        self,
        db: Session,
        min_flagged_count: int = 3,
    ) -> List[Dict[str, Any]]:
        """
        Returns accounts with multiple flagged transactions — indicators of systematic fraud.
        """
        from sqlalchemy import func

        results = (
            db.query(
                Transaction.account_id,
                func.count(RiskScore.risk_score_id).label("flagged_count"),
                func.sum(Transaction.amount).label("total_amount"),
            )
            .join(RiskScore, Transaction.transaction_id == RiskScore.transaction_id)
            .filter(RiskScore.is_flagged == True)  # noqa: E712
            .group_by(Transaction.account_id)
            .having(func.count(RiskScore.risk_score_id) >= min_flagged_count)
            .order_by(func.count(RiskScore.risk_score_id).desc())
            .limit(100)
            .all()
        )

        return [
            {
                "account_id": r.account_id,
                "flagged_transaction_count": r.flagged_count,
                "total_flagged_amount": float(r.total_amount or 0.0),
            }
            for r in results
        ]

    def run_full_aml_scan(
        self,
        db: Session,
        account_id: str,
    ) -> Dict[str, Any]:
        """
        Runs a comprehensive AML scan for an account combining all detection methods.
        """
        structuring = self.detect_structuring(db, account_id)
        layering = self.detect_layering(db, account_id)

        risk_score = 0
        patterns = []

        if structuring["detected"]:
            risk_score += 40
            patterns.append("STRUCTURING")

        if layering["detected"]:
            risk_score += 35
            patterns.append("LAYERING")

        risk_score = min(100, risk_score)

        return {
            "account_id": account_id,
            "aml_risk_score": risk_score,
            "is_high_risk": risk_score >= 50,
            "detected_patterns": patterns,
            "structuring": structuring,
            "layering": layering,
        }


aml_service = AMLService()
