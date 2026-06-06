# backend/app/simulator/device_generator.py

import random

DEVICE_TYPES = [
    "MOBILE",
    "TABLET",
    "LAPTOP",
]

OPERATING_SYSTEMS = [
    "ANDROID",
    "IOS",
    "WINDOWS",
]

def generate_devices(customers: list[dict]) -> list[dict]:

    devices = []

    counter = 1

    for customer in customers:

        device_count = random.randint(1, 3)

        for _ in range(device_count):

            devices.append(
                {
                    "device_id": f"DEV{counter:06d}",
                    "customer_id": customer["customer_id"],
                    "device_type": random.choice(
                        DEVICE_TYPES
                    ),
                    "operating_system": random.choice(
                        OPERATING_SYSTEMS
                    ),
                    "is_trusted": random.choices(
                        [True, False],
                        weights=[90, 10],
                    )[0],
                }
            )

            counter += 1

    return devices