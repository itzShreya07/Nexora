# app/rules/amount_rule.py

from app.models.transaction import Transaction


def evaluate_amount_rule(
    transaction: Transaction,
) -> dict:
    """
    Detect unusually large transactions.
    """

    amount = float(transaction.amount)

    if amount >= 100000:
        return {
            "triggered": True,
            "score": 40,
            "rule": "HIGH_AMOUNT",
            "reason": f"Transaction amount ₹{amount} exceeds ₹100,000",
        }

    if amount >= 50000:
        return {
            "triggered": True,
            "score": 20,
            "rule": "MEDIUM_AMOUNT",
            "reason": f"Transaction amount ₹{amount} exceeds ₹50,000",
        }

    return {
        "triggered": False,
        "score": 0,
        "rule": "AMOUNT",
        "reason": None,
    }