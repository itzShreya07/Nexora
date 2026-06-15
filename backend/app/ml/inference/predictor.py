# backend/app/ml/inference/predictor.py

from pathlib import Path

from joblib import load


MODEL_PATH = Path(
    "app/ml/model_registry/fraud_model_v2.joblib"
)

# Chosen after threshold analysis
FRAUD_THRESHOLD = 0.30


class FraudPredictor:

    def __init__(self):
        try:
            self.model = load(
                MODEL_PATH
            )
        except Exception:
            # Fallback to v1 legacy model if v2 is not found/trained
            legacy_path = Path("app/ml/model_registry/fraud_model_v1.joblib")
            if legacy_path.exists():
                self.model = load(legacy_path)
            else:
                self.model = None

    def predict(
        self,
        features,
    ):
        if self.model is None:
            return {
                "prediction": 0,
                "fraud_probability": 0.0,
                "threshold": FRAUD_THRESHOLD,
            }

        # If features is a dict, convert to DataFrame
        import pandas as pd
        if isinstance(features, dict):
            features = pd.DataFrame([features])

        # Enforce column ordering if model has feature_names_
        if hasattr(self.model, "feature_names_") and self.model.feature_names_ is not None:
            features = features[self.model.feature_names_]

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