# app/features/velocity_features.py

from datetime import timedelta

from sqlalchemy.orm import Session

from app.models.transaction import Transaction


def extract_velocity_features(
    db: Session,
    transaction: Transaction,
) -> dict:
    """
    Calculate transaction velocity features
    for a customer.

    Time windows:
    - 5 minutes
    - 1 hour
    - 24 hours
    - 7 days
    """

    txn_time = transaction.created_at

    count_5m = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == transaction.customer_id,
            Transaction.created_at >= txn_time - timedelta(minutes=5),
            Transaction.created_at <= txn_time,
        )
        .count()
    )

    count_1h = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == transaction.customer_id,
            Transaction.created_at >= txn_time - timedelta(hours=1),
            Transaction.created_at <= txn_time,
        )
        .count()
    )

    count_24h = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == transaction.customer_id,
            Transaction.created_at >= txn_time - timedelta(hours=24),
            Transaction.created_at <= txn_time,
        )
        .count()
    )

    count_7d = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == transaction.customer_id,
            Transaction.created_at >= txn_time - timedelta(days=7),
            Transaction.created_at <= txn_time,
        )
        .count()
    )

    return {
        "transaction_count_5m": count_5m,
        "transaction_count_1h": count_1h,
        "transaction_count_24h": count_24h,
        "transaction_count_7d": count_7d,
    }