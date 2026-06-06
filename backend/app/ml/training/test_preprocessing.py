# app/ml/training/test_preprocessing.py

from app.ml.training.preprocessing import (
    preprocess_data,
)


def test_preprocessing():

    (
        X_train,
        X_test,
        y_train,
        y_test,
    ) = preprocess_data()

    print("\n=== TRAIN ===")
    print(X_train.shape)

    print("\n=== TEST ===")
    print(X_test.shape)

    print("\n=== FRAUD TRAIN ===")
    print(y_train.value_counts())

    print("\n=== FRAUD TEST ===")
    print(y_test.value_counts())


if __name__ == "__main__":
    test_preprocessing()