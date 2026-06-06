# app/features/transaction_features.py

from app.models.transaction import Transaction


def extract_transaction_features(
    transaction: Transaction,
) -> dict:
    """
    Extract transaction-level features.

    These features come directly from the
    current transaction.
    """

    return {
        "amount": float(transaction.amount),

        "hour_of_day":
            transaction.created_at.hour,

        "day_of_week":
            transaction.created_at.weekday(),

        "is_weekend":
            int(
                transaction.created_at.weekday()
                >= 5
            ),

        "transaction_type":
            transaction.transaction_type,

        "channel":
            transaction.channel,

        "is_international":
            int(
                transaction.is_international
            ),
    }