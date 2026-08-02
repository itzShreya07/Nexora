# backend/tests/test_module_5_verification.py

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import SessionLocal
from app.models.transaction import Transaction

client = TestClient(app)


def run_module_5_verifications():
    print("\n=======================================================")
    print("MODULE 5 VERIFICATION SUITE (Graph REST APIs)")
    print("=======================================================\n")

    # Seed test transaction for feature endpoint test
    sql_db = SessionLocal()
    try:
        txn = sql_db.query(Transaction).filter(Transaction.transaction_id == "TXN_MOD5_TEST").first()
        if not txn:
            txn = Transaction(
                transaction_id="TXN_MOD5_TEST",
                customer_id="CUST_MOD2",
                account_id="ACC_MOD2",
                amount=1000.0,
                transaction_type="UPI",
                beneficiary_account="ACC_BEN_MOD5",
                merchant_id="MERCH_MOD5",
                city="Mumbai",
                state="Maharashtra",
                device_id="DEV_MOD5",
                ip_address="10.0.0.1",
                channel="MOBILE_APP",
                status="SUCCESS"
            )
            sql_db.add(txn)
            sql_db.commit()
    finally:
        sql_db.close()

    # 1. GET /graph/health
    print("[Check 1] Testing GET /graph/health...")
    res_health = client.get("/graph/health")
    assert res_health.status_code == 200
    data_health = res_health.json()
    assert "status" in data_health
    assert "connected" in data_health
    assert "node_counts" in data_health
    assert "relationship_counts" in data_health
    print(f"PASS: GET /graph/health returned HTTP 200 (Status: {data_health['status']}).")

    # 2. GET /graph/subnetwork/{account_id}
    print("\n[Check 2] Testing GET /graph/subnetwork/{account_id}...")
    res_sub = client.get("/graph/subnetwork/ACC_MOD5?depth=2")
    assert res_sub.status_code == 200
    data_sub = res_sub.json()
    assert data_sub["account_id"] == "ACC_MOD5"
    assert data_sub["depth"] == 2
    assert "nodes" in data_sub
    assert "edges" in data_sub
    print("PASS: GET /graph/subnetwork/ACC_MOD5 returned expected subnetwork structure.")

    # Validation check: depth > 3 should fail validation with 422
    res_invalid_depth = client.get("/graph/subnetwork/ACC_MOD5?depth=5")
    assert res_invalid_depth.status_code == 422
    print("PASS: GET /graph/subnetwork with invalid depth=5 correctly rejected with HTTP 422.")

    # 3. GET /graph/mule-rings
    print("\n[Check 3] Testing GET /graph/mule-rings...")
    res_mules = client.get("/graph/mule-rings")
    assert res_mules.status_code == 200
    data_mules = res_mules.json()
    assert "total_mules" in data_mules
    assert "mules" in data_mules
    print("PASS: GET /graph/mule-rings returned HTTP 200.")

    # 4. GET /graph/cycles
    print("\n[Check 4] Testing GET /graph/cycles...")
    res_cycles = client.get("/graph/cycles")
    assert res_cycles.status_code == 200
    data_cycles = res_cycles.json()
    assert "total_cycles" in data_cycles
    assert "cycles" in data_cycles
    print("PASS: GET /graph/cycles returned HTTP 200.")

    # 5. GET /graph/community/{customer_id}
    print("\n[Check 5] Testing GET /graph/community/{customer_id}...")
    res_comm = client.get("/graph/community/CUST_MOD5")
    assert res_comm.status_code == 200
    data_comm = res_comm.json()
    assert data_comm["customer_id"] == "CUST_MOD5"
    assert "shared_device_count" in data_comm
    assert "community_size" in data_comm
    print("PASS: GET /graph/community/CUST_MOD5 returned HTTP 200.")

    # 6. GET /graph/features/{transaction_id}
    print("\n[Check 6] Testing GET /graph/features/{transaction_id}...")
    res_feat = client.get("/graph/features/TXN_MOD5_TEST")
    assert res_feat.status_code == 200
    data_feat = res_feat.json()
    assert data_feat["transaction_id"] == "TXN_MOD5_TEST"
    assert "graph_features" in data_feat
    assert "graph_score" in data_feat["graph_features"]
    print("PASS: GET /graph/features/TXN_MOD5_TEST returned extracted graph features.")

    # Invalid ID 404 test
    res_404 = client.get("/graph/features/NON_EXISTENT_TXN_999")
    assert res_404.status_code == 404
    print("PASS: GET /graph/features/NON_EXISTENT_TXN_999 correctly returned HTTP 404.")

    # 7. Neo4j Outage Graceful Handling Check
    print("\n[Check 7] Verifying Neo4j outage handling across all Graph endpoints...")
    with patch("app.graph.neo4j_client.neo4j_client.verify_connectivity", return_value=False):
        h_off = client.get("/graph/health").json()
        assert h_off["status"] == "offline"
        assert h_off["connected"] is False

        sub_off = client.get("/graph/subnetwork/ACC_MOD5").json()
        assert sub_off["connected"] is False

        m_off = client.get("/graph/mule-rings").json()
        assert m_off["connected"] is False

        c_off = client.get("/graph/cycles").json()
        assert c_off["connected"] is False

        print("PASS: All Graph endpoints handle Neo4j outages gracefully without crashing.")

    print("\n=======================================================")
    print("ALL MODULE 5 VERIFICATION CHECKS PASSED (100%)")
    print("=======================================================\n")


if __name__ == "__main__":
    run_module_5_verifications()
