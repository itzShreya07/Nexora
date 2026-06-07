from pydantic import BaseModel


class FraudPredictionRequest(BaseModel):

    amount: float

    transaction_count_24h: int

    avg_transaction_amount: float

    unique_merchants_last_30d: int

    unique_cities_last_30d: int

    is_international: int


class FraudPredictionResponse(BaseModel):

    prediction: int

    fraud_probability: float

    threshold: float