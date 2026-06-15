# backend/app/ml/training/error_analysis.py

from pathlib import Path

import pandas as pd
from joblib import load

from app.ml.training.preprocessing import (
    preprocess_data,
)


MODEL_PATH = Path(
    "app/ml/model_registry/fraud_model_v2.joblib"
)


def analyze_errors():

    print("Loading model...")

    model = load(MODEL_PATH)

    (
        X_train,
        X_test,
        y_train,
        y_test,
    ) = preprocess_data()

    print("Generating predictions...")

    y_pred = model.predict(X_test)

    y_prob = model.predict_proba(
        X_test
    )[:, 1]

    results = X_test.copy()

    results["actual"] = y_test.values
    results["predicted"] = y_pred
    results["probability"] = y_prob

    # False Positives
    false_positives = results[
        (results["actual"] == 0)
        & (results["predicted"] == 1)
    ]

    # False Negatives
    false_negatives = results[
        (results["actual"] == 1)
        & (results["predicted"] == 0)
    ]

    print("\n" + "=" * 60)
    print("ERROR ANALYSIS")
    print("=" * 60)

    print(
        f"\nFalse Positives: {len(false_positives)}"
    )

    print(
        f"False Negatives: {len(false_negatives)}"
    )

    print("\nTOP 10 FALSE POSITIVES")

    print(
        false_positives[
            [
                "probability",
                "actual",
                "predicted",
            ]
        ]
        .sort_values(
            by="probability",
            ascending=False,
        )
        .head(10)
    )

    print("\nTOP 10 FALSE NEGATIVES")

    print(
        false_negatives[
            [
                "probability",
                "actual",
                "predicted",
            ]
        ]
        .sort_values(
            by="probability",
            ascending=False,
        )
        .head(10)
    )

    return (
        false_positives,
        false_negatives,
    )


if __name__ == "__main__":
    analyze_errors()