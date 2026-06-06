# backend/app/test_feature_pipeline.py

import app.models

from app.core.database import SessionLocal
from app.models.transaction import Transaction

from app.features.feature_pipeline import (
    build_feature_vector,
)


def test_feature_pipeline():

    db = SessionLocal()

    try:

        transaction = (
            db.query(Transaction)
            .first()
        )

        if not transaction:
            print("No transactions found.")
            return

        features = build_feature_vector(
            db=db,
            transaction=transaction,
        )

        print("\n" + "=" * 80)
        print("FINAL FEATURE VECTOR")
        print("=" * 80)

        for key, value in features.items():
            print(
                f"{key:<35}: {value}"
            )

        print("\nTotal Features:", len(features))

    finally:
        db.close()


if __name__ == "__main__":
    test_feature_pipeline()