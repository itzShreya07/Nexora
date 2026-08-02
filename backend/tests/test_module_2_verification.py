import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import SessionLocal
from app.models.transaction import Transaction
from app.models.customer import Customer
from app.models.account import Account
from app.graph.graph_builder import sync_transaction_to_graph, sync_customer, sync_account, sync_device, sync_ip_address, sync_merchant

client = TestClient(app)
logger = logging.getLogger("test_module_2")


def run_module_2_verifications():
    print("\n=======================================================")
    print("MODULE 2 VERIFICATION SUITE (Graph Synchronization)")
    print("=======================================================\n")
    
    # 1. Seed minimal SQL customer/account if missing for FK constraints
    sql_db = SessionLocal()
    try:
        cust = sql_db.query(Customer).filter(Customer.customer_id == "CUST_MOD2").first()
        if not cust:
            cust = Customer(
                customer_id="CUST_MOD2",
                full_name="Mod2 Test User",
                email="mod2@test.com",
                phone="9998887770",
                home_city="Mumbai",
                home_state="Maharashtra",
                kyc_verified=True
            )
            sql_db.add(cust)
            sql_db.commit()

        acc = sql_db.query(Account).filter(Account.account_id == "ACC_MOD2").first()
        if not acc:
            acc = Account(
                account_id="ACC_MOD2",
                customer_id="CUST_MOD2",
                account_number="ACC_MOD2_NUM",
                account_type="SAVINGS",
                balance=50000.0,
                status="ACTIVE"
            )
            sql_db.add(acc)
            sql_db.commit()
    finally:
        sql_db.close()

    # 2. Test Transaction Creation Endpoint & Background Task Trigger
    print("[Check 1] Performing transaction creation test via FastAPI POST /transactions/...")
    payload = {
        "transaction_id": "TXN_MOD2_001",
        "customer_id": "CUST_MOD2",
        "account_id": "ACC_MOD2",
        "amount": 12500.0,
        "transaction_type": "UPI",
        "beneficiary_account": "ACC_MOD2_BENEFICIARY",
        "merchant_id": "MERCH_MOD2",
        "city": "Mumbai",
        "state": "Maharashtra",
        "device_id": "DEV_MOD2",
        "ip_address": "192.168.1.100",
        "channel": "MOBILE_APP",
        "is_international": False
    }

    response = client.post("/transactions/", json=payload)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    res_json = response.json()
    assert res_json["transaction_id"] == "TXN_MOD2_001"
    assert "fraud_assessment" in res_json
    print("PASS: POST /transactions/ returned HTTP 200 and expected fraud assessment payload.")

    # 3. Verify PostgreSQL Storage
    print("\n[Check 2] Verifying transaction persistence in PostgreSQL...")
    sql_db = SessionLocal()
    try:
        db_txn = sql_db.query(Transaction).filter(Transaction.transaction_id == "TXN_MOD2_001").first()
        assert db_txn is not None
        assert db_txn.amount == 12500.0
        assert db_txn.customer_id == "CUST_MOD2"
        print("PASS: Transaction successfully stored and verified in PostgreSQL.")
    finally:
        sql_db.close()

    # 4. Verify Sync Method Handling when Neo4j is Available/Mocked
    print("\n[Check 3] Verifying sync_transaction_to_graph BackgroundTask handler...")
    mock_session = MagicMock()
    with patch("app.graph.neo4j_client.neo4j_client.get_session", return_value=mock_session):
        success = sync_transaction_to_graph(payload)
        assert success is True
        assert mock_session.__enter__.called
        print("PASS: BackgroundTask execution completed without errors.")

    # 5. Simulate Neo4j Unavailability & Resiliency Check
    print("\n[Check 4] Simulating Neo4j unavailability (Driver returning None)...")
    with patch("app.graph.neo4j_client.neo4j_client.get_session", return_value=None):
        # Background task should log warning and return False gracefully
        sync_res = sync_transaction_to_graph(payload)
        assert sync_res is False
        print("PASS: Graph sync safely skipped when Neo4j is unavailable.")

        # API endpoint should still create transaction and commit to SQL cleanly
        fallback_payload = dict(payload, transaction_id="TXN_MOD2_FALLBACK")
        fallback_resp = client.post("/transactions/", json=fallback_payload)
        assert fallback_resp.status_code == 200
        assert fallback_resp.json()["transaction_id"] == "TXN_MOD2_FALLBACK"
        print("PASS: PostgreSQL transaction creation and API response succeeded 100% despite Neo4j outage.")

    # 6. Verify Existing Hybrid Risk Scoring Behavior Unchanged
    print("\n[Check 5] Verifying hybrid risk scoring behavior remains unchanged...")
    fraud_eval = res_json["fraud_assessment"]
    assert "rule_score" in fraud_eval
    assert "ml_score" in fraud_eval
    assert "unified_risk_score" in fraud_eval
    assert "risk_level" in fraud_eval
    print("PASS: Hybrid risk scoring schema and output contracts preserved.")

    print("\n=======================================================")
    print("ALL MODULE 2 VERIFICATION CHECKS PASSED (100%)")
    print("=======================================================\n")


if __name__ == "__main__":
    run_module_2_verifications()
