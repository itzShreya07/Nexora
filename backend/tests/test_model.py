# backend/tests/test_model.py

import os
from pathlib import Path
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from datetime import datetime
from app.main import app
from app.core.database import get_db
from app.models.model_version import ModelVersion
from app.ml.version_manager import version_manager
from app.ml.inference.predictor import predictor

client = TestClient(app)


def test_list_models():
    """
    Tests GET /ml/models lists all trained versions.
    """
    mock_db = MagicMock(spec=Session)
    mock_versions = [
        ModelVersion(version_id="1", version="v_retrain_1", model_path="path1", dataset_size=1000, precision=0.9, recall=0.9, f1=0.9, roc_auc=0.9, accuracy=0.9, is_active=True, trained_at=datetime.utcnow()),
        ModelVersion(version_id="2", version="v_retrain_2", model_path="path2", dataset_size=1100, precision=0.92, recall=0.91, f1=0.915, roc_auc=0.93, accuracy=0.92, is_active=False, trained_at=datetime.utcnow()),
    ]
    mock_db.query.return_value.order_by.return_value.all.return_value = mock_versions

    app.dependency_overrides[get_db] = lambda: mock_db
    try:
        response = client.get("/ml/models")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["version"] == "v_retrain_1"
        assert data[1]["is_active"] is False
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_activate_model():
    """
    Tests activating a specific version and verify database fields are updated.
    """
    mock_db = MagicMock(spec=Session)
    mock_ver = ModelVersion(version_id="2", version="v_retrain_2", model_path="path2", dataset_size=1100, precision=0.92, recall=0.91, f1=0.915, roc_auc=0.93, accuracy=0.92, is_active=False, trained_at=datetime.utcnow())
    mock_db.query.return_value.filter.return_value.first.return_value = mock_ver

    app.dependency_overrides[get_db] = lambda: mock_db
    try:
        with patch("app.ml.model_registry.model_registry.load_active_model") as mock_load:
            response = client.post("/ml/models/v_retrain_2/activate")
            assert response.status_code == 200
            data = response.json()
            assert data["version"] == "v_retrain_2"
            assert data["is_active"] is True
            assert mock_load.called
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_delete_inactive_model():
    """
    Tests deleting an inactive model version successfully.
    """
    mock_db = MagicMock(spec=Session)
    mock_ver = ModelVersion(version_id="2", version="v_retrain_2", model_path="path2", dataset_size=1100, precision=0.92, recall=0.91, f1=0.915, roc_auc=0.93, accuracy=0.92, is_active=False, trained_at=datetime.utcnow())
    mock_db.query.return_value.filter.return_value.first.return_value = mock_ver

    app.dependency_overrides[get_db] = lambda: mock_db
    try:
        with patch.object(Path, "exists", return_value=True), \
             patch.object(Path, "unlink") as mock_unlink:
            response = client.delete("/ml/models/v_retrain_2")
            assert response.status_code == 200
            assert response.json()["status"] == "success"
            assert mock_unlink.called
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_delete_active_model_fails():
    """
    Tests that deleting a currently active model version is blocked.
    """
    mock_db = MagicMock(spec=Session)
    mock_ver = ModelVersion(version_id="1", version="v_retrain_1", model_path="path1", dataset_size=1000, precision=0.9, recall=0.9, f1=0.9, roc_auc=0.9, accuracy=0.9, is_active=True, trained_at=datetime.utcnow())
    mock_db.query.return_value.filter.return_value.first.return_value = mock_ver

    app.dependency_overrides[get_db] = lambda: mock_db
    try:
        response = client.delete("/ml/models/v_retrain_1")
        assert response.status_code == 400
        assert "Failed to delete" in response.json()["detail"]
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_predictor_active_model_routing():
    """
    Tests predictor correctly delegates prediction calling to the active model.
    """
    mock_model = MagicMock()
    mock_model.predict_proba.return_value = [[0.1, 0.9]]  # 90% fraud probability
    mock_model.feature_names_ = ["amount", "device_switch_count"]

    with patch("app.ml.model_registry.model_registry.get_active_model", return_value=mock_model):
        res = predictor.predict({"amount": 5000.0, "device_switch_count": 0})
        assert res["prediction"] == 1
        assert res["fraud_probability"] == 0.9
        assert mock_model.predict_proba.called
