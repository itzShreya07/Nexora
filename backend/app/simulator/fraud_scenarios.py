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


def inject_ato_fraud(
    transactions: list[dict],
    percentage: float = 0.01,
):
    """
    Account Takeover (ATO): Sudden device and IP change, followed by high-value transactions.
    """
    sample_size = int(
        len(transactions) * percentage
    )

    fraud_txns = random.sample(
        transactions,
        sample_size,
    )

    for txn in fraud_txns:
        txn["device_id"] = f"UNKNOWN_DEV_{random.randint(100000, 999999)}"
        txn["ip_address"] = f"192.168.{random.randint(1, 254)}.{random.randint(1, 254)}"
        txn["amount"] = round(random.uniform(50000, 150000), 2)
        txn["fraud_type"] = "ATO_FRAUD"

    return transactions


def inject_impossible_travel_fraud(
    transactions: list[dict],
    percentage: float = 0.01,
):
    """
    Geo Impossible Travel: consecutive transactions in distant cities in a short time window.
    """
    # Group transactions by customer
    from collections import defaultdict
    cust_txns = defaultdict(list)
    for txn in transactions:
        cust_txns[txn["customer_id"]].append(txn)

    # Sort by created_at
    for cust_id in cust_txns:
        cust_txns[cust_id].sort(key=lambda x: x["created_at"])

    # Find candidates
    candidates = []
    for cust_id, txns in cust_txns.items():
        for i in range(len(txns) - 1):
            t1 = txns[i]
            t2 = txns[i+1]
            time_diff = abs((t2["created_at"] - t1["created_at"]).total_seconds())
            if 0 < time_diff <= 3600:  # within 1 hour
                candidates.append((t1, t2))

    sample_size = int(len(transactions) * percentage)
    sample_size = min(sample_size, len(candidates))

    if sample_size > 0:
        selected = random.sample(candidates, sample_size)
        for t1, t2 in selected:
            t1["city"] = "Mumbai"
            t1["state"] = "Maharashtra"
            t2["city"] = "Bengaluru"
            t2["state"] = "Karnataka"
            t1["fraud_type"] = "IMPOSSIBLE_TRAVEL"
            t2["fraud_type"] = "IMPOSSIBLE_TRAVEL"

    return transactions


def inject_advanced_velocity_fraud(
    transactions: list[dict],
    percentage: float = 0.005,
):
    """
    Advanced Velocity: multiple high-frequency transactions for a customer.
    """
    sample_size = int(len(transactions) * percentage)
    if sample_size == 0:
        return transactions

    base_txns = random.sample(transactions, sample_size)
    new_txns = []
    idx_offset = len(transactions) + 1

    for txn in base_txns:
        num_injections = random.randint(5, 8)
        base_time = txn["created_at"]
        txn["fraud_type"] = "VELOCITY_FRAUD"

        for j in range(1, num_injections + 1):
            new_txn = txn.copy()
            new_txn["transaction_id"] = f"TXN_VEL_{idx_offset}"
            new_txn["created_at"] = base_time + timedelta(seconds=j * 15)
            new_txn["amount"] = round(random.uniform(500, 5000), 2)
            new_txn["fraud_type"] = "VELOCITY_FRAUD"
            new_txns.append(new_txn)
            idx_offset += 1

    transactions.extend(new_txns)
    return transactions