# backend/app/ml/training/threshold_analysis.py

from pathlib import Path

from joblib import load

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
)

from app.ml.training.preprocessing import (
    preprocess_data,
)


MODEL_PATH = Path(
    "app/ml/model_registry/fraud_model_v2.joblib"
)


def analyze_thresholds():

    model = load(MODEL_PATH)

    (
        X_train,
        X_test,
        y_train,
        y_test,
    ) = preprocess_data()

    probabilities = (
        model.predict_proba(X_test)[:, 1]
    )

    print("\n" + "=" * 70)
    print("THRESHOLD ANALYSIS")
    print("=" * 70)

    thresholds = [
        0.20,
        0.30,
        0.40,
        0.50,
        0.60,
        0.70,
    ]

    for threshold in thresholds:

        predictions = (
            probabilities >= threshold
        ).astype(int)

        precision = precision_score(
            y_test,
            predictions,
        )

        recall = recall_score(
            y_test,
            predictions,
        )

        f1 = f1_score(
            y_test,
            predictions,
        )

        print(
            f"\nThreshold: {threshold}"
        )

        print(
            f"Precision: {precision:.4f}"
        )

        print(
            f"Recall:    {recall:.4f}"
        )

        print(
            f"F1 Score:  {f1:.4f}"
        )


if __name__ == "__main__":
    analyze_thresholds()