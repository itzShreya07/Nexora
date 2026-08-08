# app/ml/explainability/test_shap.py

from app.ml.explainability.shap_explainer import (
    explain_features,
)

if __name__ == "__main__":
    # Test stub
    explain_features({
        "amount": 5000.0,
        "transaction_count_24h": 5,
        "transaction_count_1h": 2,
        "transaction_count_5m": 1,
        "device_switch_count": 0,
        "is_international": False,
        "merchant_risk_score": 0.1,
        "unique_cities_last_30d": 1,
        "unique_merchants_last_30d": 2,
        "days_since_last_transaction": 0.5,
    })