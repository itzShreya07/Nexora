# backend/tests/test_module_4_verification.py

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from unittest.mock import patch, MagicMock
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import SessionLocal
from app.models.transaction import Transaction
from app.models.risk_score import RiskScore
from app.services.risk_service import risk_scoring_service

client = TestClient(app)


def run_module_4_verifications():
    print("\n=======================================================")
    print("MODULE 4 VERIFICATION SUITE (Unified 3-Layer Hybrid Risk)")
    print("=======================================================\n")

    # 1. Test 3-Layer Scoring Model (60% Rules + 20% ML + 20% Graph)
    print("[Check 1] Verifying 3-layer hybrid formula calculation (60% Rules + 20% ML + 20% Graph)...")
    mock_rules_result = {
        "risk_score": 50,
        "risk_level": "MEDIUM",
        "action": "ALERT",
        "violations": ["MEDIUM_AMOUNT"],
        "reasons": ["Amount matches medium thresholds"],
    }
    mock_ml_result = {
        "prediction": 1,
        "fraud_probability": 0.80, # ml_score = 80.0
        "threshold": 0.30,
    }
    mock_graph_features = {
        "graph_score": 90.0,
        "mule_score": 85.0,
        "shared_device_count": 2,
    }

    db = MagicMock(spec=Session)
    txn = Transaction(amount=75000.0, customer_id="CUST_MOD4", account_id="ACC_MOD4")

    with patch("app.services.risk_service.evaluate_transaction", return_value=mock_rules_result), \
         patch("app.services.ml_service.ml_service.predict_transaction", return_value=mock_ml_result), \
         patch("app.services.risk_service.neo4j_client.verify_connectivity", return_value=True), \
         patch("app.services.risk_service.extract_graph_features", return_value=mock_graph_features):

        res = risk_scoring_service.calculate_hybrid_score(db, txn)

        # Expected score: 0.60 * 50 + 0.20 * 80 + 0.20 * 90 = 30 + 16 + 18 = 64.0
        assert res["rule_score"] == 50.0
        assert res["ml_score"] == 80.0
        assert res["graph_score"] == 90.0
        assert res["unified_risk_score"] == 64.0
        assert res["risk_level"] == "HIGH"
        assert res["action"] == "CREATE_CASE"
        assert res["graph_error"] is False
        print("PASS: 3-Layer Hybrid Risk calculation produced exact formula score (64.0, HIGH).")

    # 2. Test Fallback to 80/20 Model when Neo4j is Offline
    print("\n[Check 2] Verifying automatic fallback to 80/20 model when Graph is offline...")
    with patch("app.services.risk_service.evaluate_transaction", return_value=mock_rules_result), \
         patch("app.services.ml_service.ml_service.predict_transaction", return_value=mock_ml_result), \
         patch("app.services.risk_service.neo4j_client.verify_connectivity", return_value=False):

        res_fallback = risk_scoring_service.calculate_hybrid_score(db, txn)

        # Fallback 80/20 score: 0.80 * 50 + 0.20 * 80 = 40 + 16 = 56.0
        assert res_fallback["rule_score"] == 50.0
        assert res_fallback["ml_score"] == 80.0
        assert res_fallback["graph_score"] == 0.0
        assert res_fallback["unified_risk_score"] == 56.0
        assert res_fallback["risk_level"] == "MEDIUM"
        assert res_fallback["graph_error"] is True
        print("PASS: Automatic fallback to 80% Rules + 20% ML executed cleanly with graph_score = 0.0.")

    # 3. Test Floor Protection under 3-Layer Model
    print("\n[Check 3] Verifying Floor Protection under 3-Layer Risk Model...")
    mock_rules_high = {
        "risk_score": 65,
        "risk_level": "HIGH",
        "action": "CREATE_CASE",
        "violations": ["HIGH_VELOCITY"],
        "reasons": ["High velocity"],
    }
    mock_ml_low = {"prediction": 0, "fraud_probability": 0.05, "threshold": 0.30}
    mock_graph_low = {"graph_score": 0.0}

    with patch("app.services.risk_service.evaluate_transaction", return_value=mock_rules_high), \
         patch("app.services.ml_service.ml_service.predict_transaction", return_value=mock_ml_low), \
         patch("app.services.risk_service.neo4j_client.verify_connectivity", return_value=True), \
         patch("app.services.risk_service.extract_graph_features", return_value=mock_graph_low):

        res_floor = risk_scoring_service.calculate_hybrid_score(db, txn)
        # Without floor: 0.60 * 65 + 0.20 * 5 + 0 = 39 + 1 = 40.0 (MEDIUM)
        # With floor protection: unified score is floored at 60.0 (HIGH)
        assert res_floor["unified_risk_score"] == 60.0
        assert res_floor["risk_level"] == "HIGH"
        print("PASS: Floor protection successfully prevented demotion of HIGH rules flag.")

    # 4. Verify PostgreSQL RiskScore Table Persistence of graph_score
    print("\n[Check 4] Verifying graph_score persistence in PostgreSQL RiskScore model...")
    payload = {
        "transaction_id": "TXN_MOD4_PERSIST",
        "customer_id": "CUST_MOD2",
        "account_id": "ACC_MOD2",
        "amount": 25000.0,
        "transaction_type": "UPI",
        "beneficiary_account": "ACC_BEN",
        "merchant_id": "MERCH_1",
        "city": "Mumbai",
        "state": "Maharashtra",
        "device_id": "DEV_1",
        "ip_address": "10.0.0.1",
        "channel": "MOBILE_APP",
        "is_international": False
    }

    resp = client.post("/transactions/", json=payload)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"

    sql_db = SessionLocal()
    try:
        risk_rec = sql_db.query(RiskScore).filter(RiskScore.transaction_id == "TXN_MOD4_PERSIST").first()
        assert risk_rec is not None
        assert hasattr(risk_rec, "graph_score")
        print(f"PASS: RiskScore record persisted in PostgreSQL with graph_score = {risk_rec.graph_score}.")
    finally:
        sql_db.close()

    print("\n=======================================================")
    print("ALL MODULE 4 VERIFICATION CHECKS PASSED (100%)")
    print("=======================================================\n")


if __name__ == "__main__":
    run_module_4_verifications()
