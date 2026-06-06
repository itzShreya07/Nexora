# backend/app/simulator/merchant_generator.py

import random
from faker import Faker

fake = Faker("en_IN")

MERCHANT_CATEGORIES = [
    "GROCERY",
    "TRAVEL",
    "RESTAURANT",
    "ECOMMERCE",
    "HEALTHCARE",
    "EDUCATION",
    "ENTERTAINMENT",
    "UTILITIES",
]

def generate_merchants(count: int = 200) -> list[dict]:

    merchants = []

    for idx in range(1, count + 1):

        merchants.append(
            {
                "merchant_id": f"MER{idx:05d}",
                "merchant_name": fake.company(),
                "merchant_category": random.choice(
                    MERCHANT_CATEGORIES
                ),
                "city": fake.city(),
                "state": fake.state(),
                "risk_level": random.choices(
                    ["LOW", "MEDIUM", "HIGH"],
                    weights=[80, 15, 5],
                )[0],
                "status": "ACTIVE",
            }
        )

    return merchants