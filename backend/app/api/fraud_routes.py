# backend/app/api/fraud_routes.py

from fastapi import APIRouter

from app.ml.inference.predictor import predictor
from app.ml.training.preprocessing import preprocess_data


router = APIRouter(
    prefix="/fraud",
    tags=["Fraud Detection"],
)


@router.get("/test")
def test_prediction():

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

    return result