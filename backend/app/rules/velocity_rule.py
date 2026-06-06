# app/rules/velocity_rule.py

from datetime import timedelta

from sqlalchemy.orm import Session

from app.models.transaction import Transaction


def evaluate_velocity_rule(
    db: Session,
    transaction: Transaction,
) -> dict:
    """
    Detect high transaction frequency.
    """

    window_start = (
        transaction.created_at
        - timedelta(minutes=2)
    )

    txn_count = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id
            == transaction.customer_id,
            Transaction.created_at >= window_start,
            Transaction.created_at
            <= transaction.created_at,
        )
        .count()
    )

    if txn_count >= 10:
        return {
            "triggered": True,
            "score": 30,
            "rule": "HIGH_VELOCITY",
            "reason": f"{txn_count} transactions in 2 minutes",
        }

    return {
        "triggered": False,
        "score": 0,
        "rule": "VELOCITY",
        "reason": None,
    }