# backend/app/ml/inference/test_predictor.py

from app.ml.inference.predictor import (
    predictor,
)

from app.ml.training.preprocessing import (
    preprocess_data,
)


def test_predictor():

    (
        X_train,
        X_test,
        y_train,
        y_test,
    ) = preprocess_data()

    sample = X_test.iloc[[0]]

    result = predictor.predict(
        sample
    )

    print("\n===================")
    print("PREDICTION")
    print("===================")

    print(result)


if __name__ == "__main__":
    test_predictor()