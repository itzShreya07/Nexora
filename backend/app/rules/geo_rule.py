# app/rules/geo_rule.py

from sqlalchemy.orm import Session

from app.models.transaction import Transaction


def evaluate_geo_rule(
    db: Session,
    transaction: Transaction,
) -> dict:
    """
    Detect city changes.
    """

    previous_txn = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id
            == transaction.customer_id,
            Transaction.created_at
            < transaction.created_at,
        )
        .order_by(
            Transaction.created_at.desc()
        )
        .first()
    )

    if not previous_txn:
        return {
            "triggered": False,
            "score": 0,
            "rule": "GEO",
            "reason": None,
        }

    if previous_txn.city != transaction.city:
        return {
            "triggered": True,
            "score": 20,
            "rule": "CITY_CHANGE",
            "reason": (
                f"{previous_txn.city} → "
                f"{transaction.city}"
            ),
        }

    return {
        "triggered": False,
        "score": 0,
        "rule": "GEO",
        "reason": None,
    }