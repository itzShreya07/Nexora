# backend/database/seed_data.py

from app.core.database import SessionLocal

from app.models.customer import Customer
from app.models.account import Account
from app.models.merchant import Merchant
from app.models.device import Device
from app.models.transaction import Transaction
from app.models.case import Case
from app.models.alert import Alert
from app.models.risk_score import RiskScore
from app.models.notification import Notification
from app.models.investigation_log import InvestigationLog

from app.simulator.customer_generator import generate_customers
from app.simulator.account_generator import generate_accounts
from app.simulator.merchant_generator import generate_merchants
from app.simulator.device_generator import generate_devices
from app.simulator.transaction_generator import generate_transactions


def seed_database():

    db = SessionLocal()

    try:
        print("Clearing existing database tables...")
        db.query(Case).delete()
        db.query(Alert).delete()
        db.query(RiskScore).delete()
        db.query(Transaction).delete()
        db.query(Device).delete()
        db.query(Merchant).delete()
        db.query(Account).delete()
        db.query(Customer).delete()
        db.query(Notification).delete()
        db.query(InvestigationLog).delete()
        db.commit()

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
            count=2000,  # Reduced to 2000 for extremely fast real-time feature extraction
        )

        print("Injecting fraud scenarios...")
        from app.simulator.fraud_scenarios import (
            inject_high_amount_fraud,
            inject_device_fraud,
            inject_geo_fraud,
            inject_velocity_fraud,
            inject_ato_fraud,
            inject_impossible_travel_fraud,
            inject_advanced_velocity_fraud,
        )
        transactions = inject_high_amount_fraud(transactions, 0.02)
        transactions = inject_device_fraud(transactions, 0.01)
        transactions = inject_geo_fraud(transactions, 0.01)
        transactions = inject_velocity_fraud(transactions, 0.01)
        transactions = inject_ato_fraud(transactions, 0.01)
        transactions = inject_impossible_travel_fraud(transactions, 0.01)
        transactions = inject_advanced_velocity_fraud(transactions, 0.005)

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

        # Extract features for all transactions to generate nexora_dataset.csv
        print("Extracting features to generate datasets/nexora_dataset.csv...")
        import os
        import csv
        from tqdm import tqdm
        from app.features.feature_pipeline import build_feature_vector

        os.makedirs("datasets", exist_ok=True)
        dataset_path = "datasets/nexora_dataset.csv"

        # Build lookup for fraud_type by transaction_id
        fraud_lookup = {t["transaction_id"]: t.get("fraud_type") for t in transactions}

        db_txns = db.query(Transaction).order_by(Transaction.created_at.asc()).all()

        with open(dataset_path, mode="w", newline="", encoding="utf-8") as f:
            writer = None
            for db_txn in tqdm(db_txns, desc="Feature Extraction"):
                features = build_feature_vector(db, db_txn)
                fraud_type = fraud_lookup.get(db_txn.transaction_id)
                features["is_fraud"] = 1 if fraud_type else 0
                features["transaction_id"] = db_txn.transaction_id

                if writer is None:
                    writer = csv.DictWriter(f, fieldnames=features.keys())
                    writer.writeheader()
                writer.writerow(features)

        print("\n=================================")
        print("DATABASE SEEDED SUCCESSFULLY")
        print("=================================")

        print(f"Customers: {len(customers)}")
        print(f"Accounts: {len(accounts)}")
        print(f"Merchants: {len(merchants)}")
        print(f"Devices: {len(devices)}")
        print(f"Transactions: {len(db_txns)}")
        print(f"Dataset saved to: {dataset_path}")

    except Exception as e:

        db.rollback()

        print("\nERROR OCCURRED")
        print(e)

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()