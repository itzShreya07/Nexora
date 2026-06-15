# backend/app/ml/training/train_catboost.py

from pathlib import Path

import pandas as pd
from catboost import CatBoostClassifier
from joblib import dump

from app.ml.training.preprocessing import (
    preprocess_data,
)


MODEL_DIR = Path(
    "app/ml/model_registry"
)

MODEL_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


def train_model():

    print("\nLoading dataset...")

    (
        X_train,
        X_test,
        y_train,
        y_test,
    ) = preprocess_data()

    # -----------------------------------
    # DEBUGGING
    # -----------------------------------
    print("\nDtype Summary:")
    print(X_train.dtypes.value_counts())

    print("\nIdentifying categorical columns...")

    categorical_features = []

    for col in X_train.columns:

        if (
            pd.api.types.is_object_dtype(X_train[col])
            or pd.api.types.is_string_dtype(X_train[col])
            or pd.api.types.is_categorical_dtype(
                X_train[col]
            )
        ):
            categorical_features.append(col)

    print(
        f"Found {len(categorical_features)} categorical features"
    )

    if len(categorical_features) > 0:

        print("\nSample categorical columns:")

        for col in categorical_features[:20]:
            print(col)

    # -----------------------------------
    # FORCE STRING FOR CATBOOST
    # -----------------------------------
    for col in categorical_features:

        X_train[col] = (
            X_train[col]
            .astype(str)
        )

        X_test[col] = (
            X_test[col]
            .astype(str)
        )

    # -----------------------------------
    # EXTRA DEBUG
    # -----------------------------------
    print("\nColumns with non-numeric values:")

    for col in X_train.columns:

        try:
            X_train[col].astype(float)

        except Exception:

            print(
                f"{col} | dtype={X_train[col].dtype}"
            )

    print("\nTraining CatBoost model...")

    model = CatBoostClassifier(
        iterations=300,
        depth=6,
        learning_rate=0.1,
        loss_function="Logloss",
        eval_metric="AUC",
        random_seed=42,
        verbose=50,
    )

    model.fit(
        X_train,
        y_train,
        cat_features=categorical_features,
        eval_set=(
            X_test,
            y_test,
        ),
        use_best_model=True,
    )

    model_path_joblib = (
        MODEL_DIR /
        "fraud_model_v2.joblib"
    )

    model_path_cbm = (
        MODEL_DIR /
        "fraud_model_v2.cbm"
    )

    dump(
        model,
        model_path_joblib,
    )

    model.save_model(
        str(model_path_cbm)
    )

    # Write metadata.json
    import json
    metadata = {
        "active_version": "v2",
        "versions": {
            "v1": {
                "framework": "IEEE-CIS Legacy Model",
                "threshold": 0.30
            },
            "v2": {
                "framework": "CatBoostClassifier",
                "threshold": 0.30,
                "features": list(X_train.columns),
                "metrics": {
                    "iterations": 300,
                    "learning_rate": 0.1,
                    "depth": 6
                }
            }
        }
    }

    with open(MODEL_DIR / "metadata.json", "w") as f:
        json.dump(metadata, f, indent=4)

    print("\n=================================")
    print("MODEL TRAINING COMPLETE")
    print("=================================")

    print(
        f"Model saved to: {model_path_joblib} and {model_path_cbm}"
    )

    return model


if __name__ == "__main__":
    train_model()