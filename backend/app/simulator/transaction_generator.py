# backend/app/simulator/transaction_generator.py

import random
from faker import Faker

fake = Faker("en_IN")

TRANSACTION_TYPES = [
    "UPI",
    "IMPS",
    "NEFT",
    "CARD",
]

CHANNELS = [
    "MOBILE_APP",
    "WEB",
]


def generate_transaction_amount() -> float:
    """
    Generate realistic banking transaction amounts.

    Distribution:
    - 70% Small transactions
    - 25% Medium transactions
    - 5% Large transactions
    """

    bucket = random.choices(
        ["SMALL", "MEDIUM", "LARGE"],
        weights=[70, 25, 5],
    )[0]

    if bucket == "SMALL":
        return round(random.uniform(50, 2000), 2)

    if bucket == "MEDIUM":
        return round(random.uniform(2000, 25000), 2)

    return round(random.uniform(25000, 150000), 2)


def generate_transactions(
    accounts: list[dict],
    merchants: list[dict],
    devices: list[dict],
    count: int = 50000,
) -> list[dict]:
    """
    Generate synthetic transaction data.

    Args:
        accounts: Generated account records
        merchants: Generated merchant records
        devices: Generated device records
        count: Number of transactions to generate

    Returns:
        List of transaction dictionaries
    """

    transactions = []

    # Customer -> Devices lookup
    device_lookup = {}

    for device in devices:
        device_lookup.setdefault(
            device["customer_id"],
            []
        ).append(device)

    # Customer -> Favourite Merchants lookup
    customer_favorite_merchants = {}

    for account in accounts:

        customer_id = account["customer_id"]

        if customer_id not in customer_favorite_merchants:

            # FIXED BUG:
            # Never sample more merchants than exist
            favorite_count = min(
                len(merchants),
                random.randint(3, 10)
            )

            customer_favorite_merchants[
                customer_id
            ] = random.sample(
                merchants,
                favorite_count
            )

    for idx in range(1, count + 1):

        account = random.choice(accounts)

        customer_id = account["customer_id"]

        customer_devices = device_lookup.get(
            customer_id,
            []
        )

        if not customer_devices:
            continue

        device = random.choice(customer_devices)

        merchant = random.choice(
            customer_favorite_merchants[
                customer_id
            ]
        )

        transactions.append(
            {
                "transaction_id": f"TXN{idx:08d}",
                "customer_id": customer_id,
                "account_id": account["account_id"],

                "amount": generate_transaction_amount(),

                "transaction_type": random.choice(
                    TRANSACTION_TYPES
                ),

                "beneficiary_account": str(
                    random.randint(
                        100000000000,
                        999999999999,
                    )
                ),

                "merchant_id": merchant[
                    "merchant_id"
                ],

                "city": fake.city(),
                "state": fake.state(),

                "device_id": device[
                    "device_id"
                ],

                "ip_address": fake.ipv4(),

                "channel": random.choice(
                    CHANNELS
                ),

                "status": "SUCCESS",

                "is_international": False,

                "created_at": fake.date_time_between(
                    start_date="-90d",
                    end_date="now",
                ),
            }
        )

    return transactions