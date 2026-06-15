# backend/tests/test_rules.py

from app.models.transaction import Transaction
from app.rules.amount_rule import evaluate_amount_rule


def test_amount_rule():
    # Test high amount triggering
    txn_high = Transaction(amount=150000.0)
    res_high = evaluate_amount_rule(txn_high)
    assert res_high["triggered"] is True
    assert res_high["score"] == 40
    assert res_high["rule"] == "HIGH_AMOUNT"

    # Test medium amount triggering
    txn_med = Transaction(amount=75000.0)
    res_med = evaluate_amount_rule(txn_med)
    assert res_med["triggered"] is True
    assert res_med["score"] == 20
    assert res_med["rule"] == "MEDIUM_AMOUNT"

    # Test low amount (no trigger)
    txn_low = Transaction(amount=1000.0)
    res_low = evaluate_amount_rule(txn_low)
    assert res_low["triggered"] is False
    assert res_low["score"] == 0
