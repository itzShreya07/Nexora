# backend/app/ml/inference/predictor.py

from pathlib import Path

from joblib import load


from app.ml.model_registry import model_registry

# Chosen after threshold analysis
FRAUD_THRESHOLD = 0.30


class FraudPredictor:

    def __init__(self):
        pass

    def predict(
        self,
        features,
    ):
        model = model_registry.get_active_model()
        if model is None:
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
        if hasattr(model, "feature_names_") and model.feature_names_ is not None:
            features = features[model.feature_names_]

        probability = (
            model.predict_proba(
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