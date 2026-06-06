# backend/app/features/feature_pipeline.py

from sqlalchemy.orm import Session

from app.models.transaction import Transaction

from app.features.transaction_features import (
    extract_transaction_features,
)

from app.features.velocity_features import (
    extract_velocity_features,
)

from app.features.behavior_features import (
    extract_behavior_features,
)


def build_feature_vector(
    db: Session,
    transaction: Transaction,
) -> dict:
    """
    Build a complete ML-ready feature vector
    for a transaction.
    """

    features = {}

    # Transaction Features
    features.update(
        extract_transaction_features(
            transaction
        )
    )

    # Velocity Features
    features.update(
        extract_velocity_features(
            db,
            transaction,
        )
    )

    # Behavioral Features
    features.update(
        extract_behavior_features(
            db,
            transaction,
        )
    )

    return features