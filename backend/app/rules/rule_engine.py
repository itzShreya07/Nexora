# app/rules/rule_engine.py

from sqlalchemy.orm import Session

from app.models.transaction import Transaction

from app.rules.amount_rule import (
    evaluate_amount_rule,
)
from app.rules.device_rule import (
    evaluate_device_rule,
)
from app.rules.velocity_rule import (
    evaluate_velocity_rule,
)
from app.rules.geo_rule import (
    evaluate_geo_rule,
)
from app.rules.behavior_rule import (
    evaluate_behavior_rule,
)


def evaluate_transaction(
    db: Session,
    transaction: Transaction,
) -> dict:
    """
    Execute all fraud detection rules and return
    a unified risk assessment.

    Rules Executed:
    - Amount Rule
    - Device Rule
    - Velocity Rule
    - Geo Rule
    - Behavior Rule
    """

    results = []

    # -----------------------------
    # Amount Rule
    # -----------------------------
    results.append(
        evaluate_amount_rule(
            transaction
        )
    )

    # -----------------------------
    # Device Rule
    # -----------------------------
    results.append(
        evaluate_device_rule(
            db,
            transaction,
        )
    )

    # -----------------------------
    # Velocity Rule
    # -----------------------------
    results.append(
        evaluate_velocity_rule(
            db,
            transaction,
        )
    )

    # -----------------------------
    # Geo Rule
    # -----------------------------
    results.append(
        evaluate_geo_rule(
            db,
            transaction,
        )
    )

    # -----------------------------
    # Behavior Rule
    # -----------------------------
    results.append(
        evaluate_behavior_rule(
            db,
            transaction,
        )
    )

    # -----------------------------
    # Calculate Final Score
    # -----------------------------
    risk_score = sum(
        rule["score"]
        for rule in results
    )

    # Prevent score overflow
    risk_score = min(
        risk_score,
        100,
    )

    # -----------------------------
    # Collect Violations
    # -----------------------------
    violations = [
        rule["rule"]
        for rule in results
        if rule["triggered"]
    ]

    # -----------------------------
    # Collect Reasons
    # -----------------------------
    reasons = [
        rule["reason"]
        for rule in results
        if rule["reason"]
    ]

    # -----------------------------
    # Risk Classification
    # -----------------------------
    if risk_score >= 80:
        risk_level = "CRITICAL"

    elif risk_score >= 60:
        risk_level = "HIGH"

    elif risk_score >= 30:
        risk_level = "MEDIUM"

    else:
        risk_level = "LOW"

    # -----------------------------
    # Recommended Action
    # -----------------------------
    if risk_level == "CRITICAL":
        action = "FREEZE"

    elif risk_level == "HIGH":
        action = "CREATE_CASE"

    elif risk_level == "MEDIUM":
        action = "ALERT"

    else:
        action = "MONITOR"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "action": action,
        "violations": violations,
        "reasons": reasons,
        "rules_evaluated": len(results),
        "rules_triggered": len(violations),
    }