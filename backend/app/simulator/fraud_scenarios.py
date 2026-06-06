# backend/app/simulator/fraud_scenarios.py

import random
from datetime import timedelta


def inject_high_amount_fraud(
    transactions: list[dict],
    percentage: float = 0.02,
):

    sample_size = int(
        len(transactions) * percentage
    )

    fraud_txns = random.sample(
        transactions,
        sample_size,
    )

    for txn in fraud_txns:

        txn["amount"] = random.randint(
            75000,
            200000,
        )

        txn["fraud_type"] = "HIGH_AMOUNT"

    return transactions


def inject_device_fraud(
    transactions: list[dict],
    percentage: float = 0.01,
):

    sample_size = int(
        len(transactions) * percentage
    )

    fraud_txns = random.sample(
        transactions,
        sample_size,
    )

    for txn in fraud_txns:

        txn["device_id"] = (
            f"UNKNOWN_DEV_{random.randint(1,99999)}"
        )

        txn["fraud_type"] = "DEVICE_FRAUD"

    return transactions


def inject_geo_fraud(
    transactions: list[dict],
    percentage: float = 0.01,
):

    sample_size = int(
        len(transactions) * percentage
    )

    fraud_txns = random.sample(
        transactions,
        sample_size,
    )

    for txn in fraud_txns:

        txn["city"] = random.choice(
            [
                "Delhi",
                "Mumbai",
                "Kolkata",
                "Bengaluru",
            ]
        )

        txn["fraud_type"] = "GEO_FRAUD"

    return transactions


def inject_velocity_fraud(
    transactions: list[dict],
    percentage: float = 0.01,
):

    sample_size = int(
        len(transactions) * percentage
    )

    fraud_txns = random.sample(
        transactions,
        sample_size,
    )

    for txn in fraud_txns:

        base_time = txn["created_at"]

        txn["created_at"] = (
            base_time + timedelta(seconds=30)
        )

        txn["fraud_type"] = "VELOCITY_FRAUD"

    return transactions