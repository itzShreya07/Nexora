# app/ml/training/preprocessing.py

import pandas as pd
from sklearn.model_selection import train_test_split

from app.ml.training.dataset_loader import (
    load_nexora_dataset,
)


def preprocess_data():

    # -----------------------------------
    # Load Dataset
    # -----------------------------------
    df = load_nexora_dataset()

    print("Original Shape:", df.shape)

    # -----------------------------------
    # Target
    # -----------------------------------
    y = df["is_fraud"]

    # -----------------------------------
    # Features
    # Remove leakage / identifier columns
    # -----------------------------------
    X = df.drop(
        columns=[
            "is_fraud",
            "transaction_id",
        ]
    )

    # -----------------------------------
    # Missing Value Handling
    # -----------------------------------
    for col in X.columns:

        # Categorical Columns
        if (
            pd.api.types.is_object_dtype(X[col])
            or pd.api.types.is_string_dtype(X[col])
        ):

            X[col] = (
                X[col]
                .fillna("UNKNOWN")
                .astype(str)
            )

        # Numeric Columns
        else:

            X[col] = X[col].fillna(-999)

    # -----------------------------------
    # Debugging
    # -----------------------------------
    print("\nDtype Summary:")
    print(X.dtypes.value_counts())

    print("\nSample Non-Numeric Columns:")

    non_numeric_cols = []

    for col in X.columns:

        try:
            X[col].astype(float)

        except Exception:
            non_numeric_cols.append(col)

    print(non_numeric_cols[:20])

    print(
        f"\nTotal Non-Numeric Columns: "
        f"{len(non_numeric_cols)}"
    )

    # -----------------------------------
    # Train/Test Split (Time-based / Chronological)
    # -----------------------------------
    # Chronological split to prevent temporal leakage
    split_idx = int(len(X) * 0.8)
    X_train = X.iloc[:split_idx].copy()
    X_test = X.iloc[split_idx:].copy()
    y_train = y.iloc[:split_idx].copy()
    y_test = y.iloc[split_idx:].copy()

    return (
        X_train,
        X_test,
        y_train,
        y_test,
    )


if __name__ == "__main__":

    (
        X_train,
        X_test,
        y_train,
        y_test,
    ) = preprocess_data()

    print("\nTrain Shape:")
    print(X_train.shape)

    print("\nTest Shape:")
    print(X_test.shape)