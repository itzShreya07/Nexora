# backend/app/services/risk_service.py

import logging
from sqlalchemy.orm import Session
from app.models.transaction import Transaction
from app.rules.rule_engine import evaluate_transaction
from app.services.ml_service import ml_service

logger = logging.getLogger(__name__)


class RiskScoringService:

    def calculate_hybrid_score(
        self,
        db: Session,
        transaction: Transaction,
    ) -> dict:
        """
        Evaluate transaction using a hybrid Rules + ML framework.
        Rules weight: 80%
        ML weight: 20%
        Fallback behavior: If ML path fails, default to 100% Rules.
        """
        # 1. Run Rules Engine (always runs)
        rule_result = evaluate_transaction(db, transaction)
        rule_score = float(rule_result["risk_score"])
        
        ml_prob = 0.0
        ml_prediction = 0
        ml_error = False
        
        # 2. Run ML Predictor (with circuit breaker)
        try:
            ml_result = ml_service.predict_transaction(db, transaction)
            ml_prob = float(ml_result["fraud_probability"])
            ml_prediction = int(ml_result["prediction"])
        except Exception as e:
            logger.error(f"ML Prediction failed: {e}. Falling back to rules only.")
            ml_error = True

        # 3. Hybrid Scoring Logic
        if ml_error:
            # Fallback to rules only
            unified_risk_score = rule_score
            w_rules, w_ml = 1.0, 0.0
        else:
            w_rules, w_ml = 0.8, 0.2
            # ml_prob is 0.0 to 1.0, rule_score is 0 to 100
            unified_risk_score = (w_rules * rule_score) + (w_ml * ml_prob * 100.0)
            
            # Floor Protection: prevent demoting HIGH or CRITICAL rules flags
            if rule_score >= 80 and unified_risk_score < 80:
                unified_risk_score = 80.0
            elif rule_score >= 60 and unified_risk_score < 60:
                unified_risk_score = 60.0
            
        # Prevent score overflow/underflow
        unified_risk_score = min(max(unified_risk_score, 0.0), 100.0)

        # 4. Action Mapping
        if unified_risk_score >= 80:
            risk_level = "CRITICAL"
            action = "FREEZE"
        elif unified_risk_score >= 60:
            risk_level = "HIGH"
            action = "CREATE_CASE"
        elif unified_risk_score >= 30:
            risk_level = "MEDIUM"
            action = "ALERT"
        else:
            risk_level = "LOW"
            action = "MONITOR"

        return {
            "rule_score": rule_score,
            "rule_risk_level": rule_result["risk_level"],
            "ml_score": ml_prob * 100.0,
            "ml_probability": ml_prob,
            "ml_prediction": ml_prediction,
            "unified_risk_score": unified_risk_score,
            "risk_level": risk_level,
            "action": action,
            "violations": rule_result.get("violations", []),
            "reasons": rule_result.get("reasons", []),
            "ml_error": ml_error,
        }


risk_scoring_service = RiskScoringService()
