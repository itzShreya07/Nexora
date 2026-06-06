# app/rules/behavior_rule.py

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.transaction import Transaction


def evaluate_behavior_rule(
    db: Session,
    transaction: Transaction,
) -> dict:
    """
    Detect abnormal spending behavior by comparing
    the current transaction amount against the
    customer's historical average transaction amount.
    """

    avg_amount = (
        db.query(
            func.avg(Transaction.amount)
        )
        .filter(
            Transaction.customer_id
            == transaction.customer_id,
            Transaction.transaction_id
            != transaction.transaction_id,
        )
        .scalar()
    )

    # New customer / no history
    if avg_amount is None:
        return {
            "triggered": False,
            "score": 0,
            "rule": "BEHAVIOR",
            "reason": None,
        }

    current_amount = float(transaction.amount)
    historical_avg = float(avg_amount)

    # 10x normal spending
    if current_amount >= historical_avg * 10:
        return {
            "triggered": True,
            "score": 30,
            "rule": "EXTREME_BEHAVIOR_CHANGE",
            "reason": (
                f"Current amount ₹{current_amount:.2f} "
                f"is >10x historical average "
                f"₹{historical_avg:.2f}"
            ),
        }

    # 5x normal spending
    if current_amount >= historical_avg * 5:
        return {
            "triggered": True,
            "score": 20,
            "rule": "HIGH_BEHAVIOR_CHANGE",
            "reason": (
                f"Current amount ₹{current_amount:.2f} "
                f"is >5x historical average "
                f"₹{historical_avg:.2f}"
            ),
        }

    # 3x normal spending
    if current_amount >= historical_avg * 3:
        return {
            "triggered": True,
            "score": 10,
            "rule": "MODERATE_BEHAVIOR_CHANGE",
            "reason": (
                f"Current amount ₹{current_amount:.2f} "
                f"is >3x historical average "
                f"₹{historical_avg:.2f}"
            ),
        }

    return {
        "triggered": False,
        "score": 0,
        "rule": "BEHAVIOR",
        "reason": None,
    }