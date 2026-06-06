# backend/app/ml/training/evaluate_model.py

from pathlib import Path

from joblib import load

from sklearn.metrics import (
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

from app.ml.training.preprocessing import (
    preprocess_data,
)


MODEL_PATH = Path(
    "app/ml/model_registry/fraud_model_v1.joblib"
)


def evaluate_model():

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

    auc = roc_auc_score(
        y_test,
        y_prob,
    )

    precision = precision_score(
        y_test,
        y_pred,
    )

    recall = recall_score(
        y_test,
        y_pred,
    )

    f1 = f1_score(
        y_test,
        y_pred,
    )

    cm = confusion_matrix(
        y_test,
        y_pred,
    )

    print("\n" + "=" * 60)
    print("MODEL EVALUATION")
    print("=" * 60)

    print(f"\nAUC       : {auc:.4f}")
    print(f"Precision : {precision:.4f}")
    print(f"Recall    : {recall:.4f}")
    print(f"F1 Score  : {f1:.4f}")

    print("\nConfusion Matrix:")
    print(cm)

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            y_pred,
        )
    )


if __name__ == "__main__":
    evaluate_model()