# backend/app/simulator/customer_generator.py

from faker import Faker

fake = Faker("en_IN")


def generate_customers(count: int = 1000) -> list[dict]:
    customers = []

    for idx in range(1, count + 1):
        customers.append(
            {
                "customer_id": f"CUST{idx:06d}",
                "full_name": fake.name(),
                "email": fake.unique.email(),
                "phone": fake.unique.msisdn()[:10],
                "home_city": fake.city(),
                "home_state": fake.state(),
                "kyc_verified": True,
            }
        )

    return customers