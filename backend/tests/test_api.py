# backend/tests/test_api.py

from app.main import app


def test_root():
    assert app.title == "Nexora Fraud Detection Platform"
    assert app.version == "1.0.0"

