# backend/app/ml/training/feature_selection.py

from joblib import load
import pandas as pd

from app.ml.training.preprocessing import (
    preprocess_data,
)


MODEL_PATH = (
    "app/ml/model_registry/fraud_model_v1.joblib"
)


def get_feature_importance():

    model = load(MODEL_PATH)

    (
        X_train,
        _,
        _,
        _,
    ) = preprocess_data()

    importance = pd.DataFrame(
        {
            "feature": X_train.columns,
            "importance": model.feature_importances_,
        }
    )

    importance = (
        importance
        .sort_values(
            by="importance",
            ascending=False,
        )
    )

    print(
        importance.head(50)
    )

    return importance


if __name__ == "__main__":
    get_feature_importance()