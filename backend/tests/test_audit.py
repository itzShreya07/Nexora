# backend/tests/test_audit.py

import json
from unittest.mock import MagicMock, patch
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.core.database import get_db
from app.models.audit_log import AuditLog
from app.services.audit_service import audit_service

client = TestClient(app)


def test_log_action_success():
    """
    Tests direct audit log creation via audit_service.
    """
    mock_db = MagicMock(spec=Session)
    
    # We mock the return of the log creation
    log = audit_service.log_action(
        db=mock_db,
        action="TEST_ACTION",
        user_id="USER_1",
        username="user_test",
        role="analyst",
        entity_type="CASE",
        entity_id="CASE_100",
        status="SUCCESS",
        ip_address="127.0.0.1",
        user_agent="pytest",
        request_method="POST",
        request_path="/cases",
        metadata_json={"test": True},
        duration_ms=10,
    )
    
    assert log.action == "TEST_ACTION"
    assert log.username == "user_test"
    assert log.status == "SUCCESS"
    assert mock_db.add.called
    assert mock_db.commit.called


def test_get_logs_endpoint():
    """
    Tests GET /audit retrieves paginated logs.
    """
    mock_db = MagicMock(spec=Session)
    mock_logs = [
        AuditLog(
            id="1",
            timestamp=datetime.utcnow(),
            action="USER_LOGIN",
            status="SUCCESS",
            username="admin",
            ip_address="127.0.0.1",
        )
    ]
    
    # Mock return values for service methods
    with patch("app.services.audit_service.audit_service.get_logs", return_value=(mock_logs, 1)):
        app.dependency_overrides[get_db] = lambda: mock_db
        try:
            response = client.get("/audit?skip=0&limit=10&search=admin")
            assert response.status_code == 200
            data = response.json()
            assert data["total"] == 1
            assert len(data["logs"]) == 1
            assert data["logs"][0]["username"] == "admin"
            assert data["logs"][0]["action"] == "USER_LOGIN"
        finally:
            app.dependency_overrides.pop(get_db, None)


def test_get_stats_endpoint():
    """
    Tests GET /audit/stats retrieves stats summary.
    """
    mock_db = MagicMock(spec=Session)
    mock_stats = {
        "total_logs": 100,
        "success_count": 95,
        "failed_count": 5,
        "by_action": {"USER_LOGIN": 50, "TRANSACTION_CREATION": 50},
        "by_role": {"admin": 80, "analyst": 20},
    }

    with patch("app.services.audit_service.audit_service.get_stats", return_value=mock_stats):
        app.dependency_overrides[get_db] = lambda: mock_db
        try:
            response = client.get("/audit/stats")
            assert response.status_code == 200
            assert response.json()["total_logs"] == 100
        finally:
            app.dependency_overrides.pop(get_db, None)


def test_export_audit_logs():
    """
    Tests GET /audit/export generates CSV files.
    """
    mock_db = MagicMock(spec=Session)
    mock_logs = [
        AuditLog(
            id="1",
            timestamp=datetime.utcnow(),
            action="USER_LOGIN",
            status="SUCCESS",
            username="admin",
            ip_address="127.0.0.1",
        )
    ]

    with patch("app.services.audit_service.audit_service.get_logs", return_value=(mock_logs, 1)):
        app.dependency_overrides[get_db] = lambda: mock_db
        try:
            response = client.get("/audit/export")
            assert response.status_code == 200
            assert response.headers["Content-Disposition"] == "attachment; filename=audit_logs.csv"
            assert "Timestamp" in response.text
            assert "USER_LOGIN" in response.text
        finally:
            app.dependency_overrides.pop(get_db, None)


def test_middleware_logging():
    """
    Tests that requests automatically trigger the audit logging middleware.
    """
    # Trigger a request that is mapped to middleware
    # (e.g. GET /health is ignored, but POST /feedback/ is logged)
    mock_db = MagicMock(spec=Session)
    
    # Mock transaction and feedback checks to return valid instances or mock values
    # We will override db dependency injection to return mock_db
    app.dependency_overrides[get_db] = lambda: mock_db
    
    try:
        # Patch log_action to verify it's called automatically by the middleware
        with patch("app.services.audit_service.audit_service.log_action") as mock_log_action:
            # Run post request which triggers middleware for feedback creation
            response = client.post("/feedback/", json={
                "transaction_id": "TXN_NONEXISTENT_FOR_MIDDLEWARE_TEST",
                "investigator": "admin",
                "label": "FRAUD",
            })
            # It fails with 404/409 or success, but either way it triggers middleware!
            assert response.status_code in [404, 201, 400, 409]
            assert mock_log_action.called
            # Ensure it logged with correct action
            args, kwargs = mock_log_action.call_args
            assert kwargs["action"] == "INVESTIGATOR_FEEDBACK_SUBMISSION"
            assert kwargs["entity_type"] == "FEEDBACK"
    finally:
        app.dependency_overrides.pop(get_db, None)
