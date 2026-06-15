# app/features/behavior_features.py

from datetime import timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.merchant import Merchant


def extract_behavior_features(
    db: Session,
    transaction: Transaction,
) -> dict:
    """
    Customer behavioral profile features.
    """

    customer_id = transaction.customer_id

    avg_amount = (
        db.query(func.avg(Transaction.amount))
        .filter(
            Transaction.customer_id == customer_id
        )
        .scalar()
    )

    max_amount = (
        db.query(func.max(Transaction.amount))
        .filter(
            Transaction.customer_id == customer_id
        )
        .scalar()
    )

    previous_txn = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.created_at < transaction.created_at,
        )
        .order_by(
            Transaction.created_at.desc()
        )
        .first()
    )

    if previous_txn:
        days_since_last_txn = (
            transaction.created_at -
            previous_txn.created_at
        ).days
    else:
        days_since_last_txn = -1

    unique_merchants = (
        db.query(Transaction.merchant_id)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.created_at >= (
                transaction.created_at -
                timedelta(days=30)
            ),
        )
        .distinct()
        .count()
    )

    unique_cities = (
        db.query(Transaction.city)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.created_at >= (
                transaction.created_at -
                timedelta(days=30)
            ),
        )
        .distinct()
        .count()
    )

    # 1. device_switch_count (unique devices in the last 30 days)
    device_switch_count = (
        db.query(Transaction.device_id)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.created_at >= (
                transaction.created_at -
                timedelta(days=30)
            ),
        )
        .distinct()
        .count()
    )

    # 2. merchant_risk_score
    merchant_risk_score = 0.1
    if transaction.merchant_id:
        merchant = (
            db.query(Merchant)
            .filter(Merchant.merchant_id == transaction.merchant_id)
            .first()
        )
        if merchant:
            risk_level = merchant.risk_level.upper()
            if risk_level == "HIGH":
                merchant_risk_score = 0.9
            elif risk_level == "MEDIUM":
                merchant_risk_score = 0.5
            else:
                merchant_risk_score = 0.1

    return {
        "avg_transaction_amount":
            float(avg_amount or 0),

        "max_transaction_amount":
            float(max_amount or 0),

        "days_since_last_transaction":
            days_since_last_txn,

        "unique_merchants_last_30d":
            unique_merchants,

        "unique_cities_last_30d":
            unique_cities,

        "device_switch_count":
            device_switch_count,

        "merchant_risk_score":
            merchant_risk_score,
    }