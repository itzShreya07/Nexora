# backend/app/simulator/account_generator.py

import random


ACCOUNT_TYPES = [
    "SAVINGS",
    "CURRENT",
]


def generate_accounts(
    customers: list[dict],
    accounts_per_customer: int = 2,
) -> list[dict]:

    accounts = []

    counter = 1

    for customer in customers:
        for _ in range(accounts_per_customer):

            accounts.append(
                {
                    "account_id": f"ACC{counter:06d}",
                    "customer_id": customer["customer_id"],
                    "account_number": str(
                        random.randint(
                            100000000000,
                            999999999999,
                        )
                    ),
                    "account_type": random.choice(
                        ACCOUNT_TYPES
                    ),
                    "balance": round(
                        random.uniform(
                            5000,
                            500000,
                        ),
                        2,
                    ),
                    "status": "ACTIVE",
                }
            )

            counter += 1

    return accounts