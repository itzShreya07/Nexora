# backend/tests/test_feedback.py

from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.core.database import get_db
from app.models.transaction import Transaction
from app.models.feedback import Feedback

client = TestClient(app)


def test_submit_feedback_success():
    """
    Tests successful feedback submission when the transaction exists and has no previous feedback.
    """
    mock_db = MagicMock(spec=Session)

    # Mock transaction check: exists
    mock_txn = Transaction(transaction_id="TXN_TEST_123")
    # Mock feedback check: does not exist (returns None)
    mock_db.query.return_value.filter.return_value.first.side_effect = [mock_txn, None]

    # Override database dependency injection
    app.dependency_overrides[get_db] = lambda: mock_db

    payload = {
        "transaction_id": "TXN_TEST_123",
        "investigator": "investigator_alpha",
        "label": "FRAUD",
        "notes": "Verified fraud signature on device."
    }

    try:
        response = client.post("/feedback/", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["transaction_id"] == "TXN_TEST_123"
        assert data["label"] == "FRAUD"
        assert data["investigator"] == "investigator_alpha"
        assert "feedback_id" in data
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_submit_feedback_missing_transaction():
    """
    Tests feedback submission failing when transaction is not found.
    """
    mock_db = MagicMock(spec=Session)
    mock_db.query.return_value.filter.return_value.first.return_value = None

    app.dependency_overrides[get_db] = lambda: mock_db

    payload = {
        "transaction_id": "NON_EXISTENT",
        "investigator": "investigator_alpha",
        "label": "FRAUD",
    }

    try:
        response = client.post("/feedback/", json=payload)
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_submit_feedback_duplicate():
    """
    Tests feedback submission failing when feedback already exists for the transaction.
    """
    mock_db = MagicMock(spec=Session)

    mock_txn = Transaction(transaction_id="TXN_DUP")
    mock_existing_feedback = Feedback(feedback_id="FB_EXISTING", transaction_id="TXN_DUP")
    mock_db.query.return_value.filter.return_value.first.side_effect = [mock_txn, mock_existing_feedback]

    app.dependency_overrides[get_db] = lambda: mock_db

    payload = {
        "transaction_id": "TXN_DUP",
        "investigator": "investigator_alpha",
        "label": "FALSE_POSITIVE",
    }

    try:
        response = client.post("/feedback/", json=payload)
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]
    finally:
        app.dependency_overrides.pop(get_db, None)
