# backend/app/ml/inference/predictor.py

from pathlib import Path

from joblib import load


MODEL_PATH = Path(
    "app/ml/model_registry/fraud_model_v1.joblib"
)

# Chosen after threshold analysis
FRAUD_THRESHOLD = 0.30


class FraudPredictor:

    def __init__(self):

        self.model = load(
            MODEL_PATH
        )

    def predict(
        self,
        features,
    ):

        probability = (
            self.model.predict_proba(
                features
            )[0][1]
        )

        prediction = (
            1
            if probability >= FRAUD_THRESHOLD
            else 0
        )

        return {
            "prediction": prediction,
            "fraud_probability": round(
                float(probability),
                4,
            ),
            "threshold": FRAUD_THRESHOLD,
        }


predictor = FraudPredictor()