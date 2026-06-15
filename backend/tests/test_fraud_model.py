# backend/tests/test_fraud_model.py

from app.ml.inference.predictor import FraudPredictor


def test_fraud_predictor_inference():
    predictor = FraudPredictor()
    
    features = {
        "amount": 1000.0,
        "hour_of_day": 12,
        "day_of_week": 1,
        "is_weekend": 0,
        "transaction_type": "UPI",
        "channel": "MOBILE_APP",
        "is_international": 0,
        "transaction_count_5m": 1,
        "transaction_count_1h": 1,
        "transaction_count_24h": 1,
        "transaction_count_7d": 1,
        "avg_transaction_amount": 1000.0,
        "max_transaction_amount": 1000.0,
        "days_since_last_transaction": -1,
        "unique_merchants_last_30d": 1,
        "unique_cities_last_30d": 1,
        "device_switch_count": 1,
        "merchant_risk_score": 0.1
    }
    
    res = predictor.predict(features)
    assert "prediction" in res
    assert "fraud_probability" in res
    assert "threshold" in res
    assert isinstance(res["fraud_probability"], float)
