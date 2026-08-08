# backend/tests/test_risk_engine.py

from unittest.mock import MagicMock, patch
from sqlalchemy.orm import Session
from app.models.transaction import Transaction
from app.services.risk_service import risk_scoring_service


def test_hybrid_scoring_success():
    # Mock evaluate_transaction to return a score of 50
    mock_rules_result = {
        "risk_score": 50,
        "risk_level": "MEDIUM",
        "action": "ALERT",
        "violations": ["MEDIUM_AMOUNT"],
        "reasons": ["Amount matches medium thresholds"],
    }
    
    # Mock predict_transaction to return a probability of 0.8
    mock_ml_result = {
        "prediction": 1,
        "fraud_probability": 0.8,
        "threshold": 0.30,
    }
    
    db = MagicMock(spec=Session)
    txn = Transaction(amount=75000.0, customer_id="CUST0001")
    
    with patch("app.services.risk_service.evaluate_transaction", return_value=mock_rules_result), \
         patch("app.services.ml_service.ml_service.predict_transaction", return_value=mock_ml_result):
         
        res = risk_scoring_service.calculate_hybrid_score(db, txn)
        
        # Unified score = 0.80 * 50 + 0.20 * (0.8 * 100) = 40 + 16 = 56
        assert res["rule_score"] == 50.0
        assert res["ml_probability"] == 0.8
        assert res["ml_score"] == 80.0
        assert res["unified_risk_score"] == 56.0
        assert res["risk_level"] == "MEDIUM"
        assert res["ml_error"] is False


def test_hybrid_scoring_fallback():
    # Mock evaluate_transaction to return a score of 50
    mock_rules_result = {
        "risk_score": 50,
        "risk_level": "MEDIUM",
        "action": "ALERT",
        "violations": ["MEDIUM_AMOUNT"],
        "reasons": ["Amount matches medium thresholds"],
    }
    
    db = MagicMock(spec=Session)
    txn = Transaction(amount=75000.0, customer_id="CUST0001")
    
    # Force ML predict_transaction to raise an exception
    with patch("app.services.risk_service.evaluate_transaction", return_value=mock_rules_result), \
         patch("app.services.ml_service.ml_service.predict_transaction", side_effect=Exception("Predictor error")):
         
        res = risk_scoring_service.calculate_hybrid_score(db, txn)
        
        # Unified score = rule_score = 50.0 (fallback)
        assert res["rule_score"] == 50.0
        assert res["ml_error"] is True
        assert res["unified_risk_score"] == 50.0
        assert res["risk_level"] == "MEDIUM"


def test_floor_protection_high():
    # Rules score = 65, ML prob = 0.05
    # Without floor: 0.8 * 65 + 0.2 * 5 = 52 + 1 = 53 (MEDIUM)
    # With floor protection: unified score is 60.0 (HIGH)
    mock_rules_result = {
        "risk_score": 65,
        "risk_level": "HIGH",
        "action": "CREATE_CASE",
        "violations": ["VELOCITY_SPIKE"],
        "reasons": ["High velocity detected"],
    }
    
    mock_ml_result = {
        "prediction": 0,
        "fraud_probability": 0.05,
        "threshold": 0.30,
    }
    
    db = MagicMock(spec=Session)
    txn = Transaction(amount=75000.0, customer_id="CUST0001")
    
    with patch("app.services.risk_service.evaluate_transaction", return_value=mock_rules_result), \
         patch("app.services.ml_service.ml_service.predict_transaction", return_value=mock_ml_result):
         
        res = risk_scoring_service.calculate_hybrid_score(db, txn)
        
        assert res["rule_score"] == 65.0
        assert res["ml_probability"] == 0.05
        assert res["ml_score"] == 5.0
        assert res["unified_risk_score"] == 60.0
        assert res["risk_level"] == "HIGH"
        assert res["action"] == "CREATE_CASE"
        assert res["ml_error"] is False


def test_floor_protection_critical():
    # Rules score = 85, ML prob = 0.05
    # Without floor: 0.8 * 85 + 0.2 * 5 = 68 + 1 = 69 (HIGH)
    # With floor protection: unified score is 80.0 (CRITICAL)
    mock_rules_result = {
        "risk_score": 85,
        "risk_level": "CRITICAL",
        "action": "FREEZE",
        "violations": ["CRITICAL_AMOUNT"],
        "reasons": ["Transaction exceeds critical thresholds"],
    }
    
    mock_ml_result = {
        "prediction": 0,
        "fraud_probability": 0.05,
        "threshold": 0.30,
    }
    
    db = MagicMock(spec=Session)
    txn = Transaction(amount=250000.0, customer_id="CUST0001")
    
    with patch("app.services.risk_service.evaluate_transaction", return_value=mock_rules_result), \
         patch("app.services.ml_service.ml_service.predict_transaction", return_value=mock_ml_result):
         
        res = risk_scoring_service.calculate_hybrid_score(db, txn)
        
        assert res["rule_score"] == 85.0
        assert res["ml_probability"] == 0.05
        assert res["ml_score"] == 5.0
        assert res["unified_risk_score"] == 80.0
        assert res["risk_level"] == "CRITICAL"
        assert res["action"] == "FREEZE"
        assert res["ml_error"] is False


def test_unified_scoring_drives_case_alert():
    from app.api.transaction_routes import create_transaction
    from app.schemas.transaction_schema import TransactionCreate
    from app.models.case import Case
    from app.models.alert import Alert

    mock_hybrid_result = {
        "rule_score": 50.0,
        "rule_risk_level": "MEDIUM",
        "ml_score": 90.0,
        "ml_probability": 0.90,
        "ml_prediction": 1,
        "unified_risk_score": 68.0,
        "risk_level": "HIGH",
        "action": "CREATE_CASE",
        "violations": ["CITY_CHANGE"],
        "reasons": ["High ML probability combined with Rules"],
        "ml_error": False,
    }

    db = MagicMock(spec=Session)
    db.query.return_value.filter.return_value.first.return_value = None
    added_objects = []
    db.add.side_effect = added_objects.append

    payload = TransactionCreate(
        transaction_id="TXN9999",
        customer_id="CUST9999",
        account_id="ACC9999",
        amount=50000.0,
        transaction_type="UPI",
        beneficiary_account="BEN9999",
        merchant_id="MERCH9999",
        city="Mumbai",
        state="Maharashtra",
        device_id="DEV9999",
        ip_address="192.168.1.1",
        channel="MOBILE_APP",
        is_international=False,
    )

    with patch("app.services.risk_service.risk_scoring_service.calculate_hybrid_score", return_value=mock_hybrid_result):
        res = create_transaction(payload, db)
        
        cases_created = [obj for obj in added_objects if isinstance(obj, Case)]
        alerts_created = [obj for obj in added_objects if isinstance(obj, Alert)]
        
        assert len(cases_created) == 1
        assert cases_created[0].priority == "HIGH"
        assert cases_created[0].transaction_id == "TXN9999"
        
        assert len(alerts_created) == 1
        assert alerts_created[0].risk_level == "HIGH"
        assert alerts_created[0].message == "HIGH risk transaction detected (Hybrid fraud scoring)"
        
        assert res["case_created"] is True


def test_unified_scoring_does_not_create_case_for_medium():
    from app.api.transaction_routes import create_transaction
    from app.schemas.transaction_schema import TransactionCreate
    from app.models.case import Case
    from app.models.alert import Alert

    mock_hybrid_result = {
        "rule_score": 50.0,
        "rule_risk_level": "MEDIUM",
        "ml_score": 10.0,
        "ml_probability": 0.10,
        "ml_prediction": 0,
        "unified_risk_score": 42.0,
        "risk_level": "MEDIUM",
        "action": "ALERT",
        "violations": [],
        "reasons": [],
        "ml_error": False,
    }

    db = MagicMock(spec=Session)
    db.query.return_value.filter.return_value.first.return_value = None
    added_objects = []
    db.add.side_effect = added_objects.append

    payload = TransactionCreate(
        transaction_id="TXN9998",
        customer_id="CUST9998",
        account_id="ACC9998",
        amount=50000.0,
        transaction_type="UPI",
        beneficiary_account="BEN9998",
        merchant_id="MERCH9998",
        city="Mumbai",
        state="Maharashtra",
        device_id="DEV9998",
        ip_address="192.168.1.1",
        channel="MOBILE_APP",
        is_international=False,
    )

    with patch("app.services.risk_service.risk_scoring_service.calculate_hybrid_score", return_value=mock_hybrid_result):
        res = create_transaction(payload, db)
        
        cases_created = [obj for obj in added_objects if isinstance(obj, Case)]
        alerts_created = [obj for obj in added_objects if isinstance(obj, Alert)]
        
        assert len(cases_created) == 0
        assert len(alerts_created) == 0
        assert res["case_created"] is False
