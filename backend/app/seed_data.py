# backend/database/seed_data.py

from app.core.database import SessionLocal

from app.models.customer import Customer
from app.models.account import Account
from app.models.merchant import Merchant
from app.models.device import Device
from app.models.transaction import Transaction

from app.simulator.customer_generator import generate_customers
from app.simulator.account_generator import generate_accounts
from app.simulator.merchant_generator import generate_merchants
from app.simulator.device_generator import generate_devices
from app.simulator.transaction_generator import generate_transactions


def seed_database():

    db = SessionLocal()

    try:

        print("Generating customers...")
        customers = generate_customers(1000)

        print("Generating accounts...")
        accounts = generate_accounts(
            customers,
            accounts_per_customer=5,
        )

        print("Generating merchants...")
        merchants = generate_merchants(200)

        print("Generating devices...")
        devices = generate_devices(customers)

        print("Generating transactions...")
        transactions = generate_transactions(
            accounts=accounts,
            merchants=merchants,
            devices=devices,
            count=50000,
        )

        print("Inserting customers...")

        db.bulk_insert_mappings(
            Customer,
            customers,
        )

        db.commit()

        print("Inserting accounts...")

        db.bulk_insert_mappings(
            Account,
            accounts,
        )

        db.commit()

        print("Inserting merchants...")

        db.bulk_insert_mappings(
            Merchant,
            merchants,
        )

        db.commit()

        print("Inserting devices...")

        db.bulk_insert_mappings(
            Device,
            devices,
        )

        db.commit()

        print("Inserting transactions...")

        db.bulk_insert_mappings(
            Transaction,
            transactions,
        )

        db.commit()

        print("\n=================================")
        print("DATABASE SEEDED SUCCESSFULLY")
        print("=================================")

        print(f"Customers: {len(customers)}")
        print(f"Accounts: {len(accounts)}")
        print(f"Merchants: {len(merchants)}")
        print(f"Devices: {len(devices)}")
        print(f"Transactions: {len(transactions)}")

    except Exception as e:

        db.rollback()

        print("\nERROR OCCURRED")
        print(e)

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()