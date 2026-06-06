# backend/app/test_rule_engine.py

import app.models

from app.core.database import SessionLocal
from app.models.transaction import Transaction
from app.rules.rule_engine import evaluate_transaction


def test_rule_engine():

    db = SessionLocal()

    try:

        transactions = (
            db.query(Transaction)
            .limit(20)
            .all()
        )

        if not transactions:
            print("No transactions found in database.")
            return

        print("\n" + "=" * 100)
        print("RULE ENGINE TEST")
        print("=" * 100)

        for transaction in transactions:

            result = evaluate_transaction(
                db=db,
                transaction=transaction,
            )

            print("\n" + "-" * 100)

            print(
                f"Transaction ID : {transaction.transaction_id}"
            )

            print(
                f"Customer ID    : {transaction.customer_id}"
            )

            print(
                f"Amount         : ₹{transaction.amount}"
            )

            print(
                f"City           : {transaction.city}"
            )

            print(
                f"Device ID      : {transaction.device_id}"
            )

            print(
                f"Risk Score     : {result['risk_score']}"
            )

            print(
                f"Risk Level     : {result['risk_level']}"
            )

            print(
                f"Action         : {result['action']}"
            )

            print(
                f"Violations     : {result['violations']}"
            )

            print(
                f"Reasons        : {result['reasons']}"
            )

        print("\n" + "=" * 100)
        print("RULE ENGINE TEST COMPLETED")
        print("=" * 100)

    except Exception as e:

        print("\nERROR:")
        print(e)

    finally:
        db.close()


if __name__ == "__main__":
    test_rule_engine()