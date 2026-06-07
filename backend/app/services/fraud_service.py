# backend/app/services/fraud_service.py

from sqlalchemy.orm import Session

from app.models.transaction import Transaction

from app.rules.rule_engine import (
    evaluate_transaction,
)


class FraudService:

    def evaluate(
        self,
        db: Session,
        transaction: Transaction,
    ):

        rule_result = evaluate_transaction(
            db,
            transaction,
        )

        return {
            "rule_engine": rule_result,
            "final_decision": rule_result["action"],
        }


fraud_service = FraudService()