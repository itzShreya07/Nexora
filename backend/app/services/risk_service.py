# backend/app/services/risk_service.py

import logging
from sqlalchemy.orm import Session
from app.models.transaction import Transaction
from app.rules.rule_engine import evaluate_transaction
from app.services.ml_service import ml_service
from app.features.graph_features import extract_graph_features
from app.graph.neo4j_client import neo4j_client

logger = logging.getLogger(__name__)


class RiskScoringService:

    def calculate_hybrid_score(
        self,
        db: Session,
        transaction: Transaction,
    ) -> dict:
        """
        Evaluate transaction using a 3-layer Hybrid Rules + ML + Graph framework.
        Rules weight: 60%
        ML weight: 20%
        Graph weight: 20%
        
        Fallback behavior:
        - If Graph path fails or is unavailable, fallback to 80% Rules + 20% ML.
        - If ML path fails, fallback to remaining active layers (or 100% Rules).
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
            logger.error(f"ML Prediction failed: {e}. Falling back to rules/graph.")
            ml_error = True

        # 3. Run Graph Intelligence (with fallback)
        graph_score = 0.0
        graph_error = False
        try:
            if neo4j_client.verify_connectivity():
                graph_features = extract_graph_features(transaction)
                graph_score = float(graph_features.get("graph_score", 0.0))
            else:
                graph_error = True
        except Exception as e:
            logger.warning(f"Graph score calculation failed: {e}. Falling back to 80/20 model.")
            graph_error = True
            graph_score = 0.0

        # 4. Hybrid Scoring Logic (60 / 20 / 20 with dynamic fallbacks)
        if not ml_error and not graph_error:
            # 3-Layer Model: 60% Rules + 20% ML + 20% Graph
            w_rules, w_ml, w_graph = 0.60, 0.20, 0.20
            unified_risk_score = (w_rules * rule_score) + (w_ml * ml_prob * 100.0) + (w_graph * graph_score)
        elif not ml_error and graph_error:
            # 2-Layer Model Fallback: 80% Rules + 20% ML
            w_rules, w_ml = 0.80, 0.20
            unified_risk_score = (w_rules * rule_score) + (w_ml * ml_prob * 100.0)
        elif ml_error and not graph_error:
            # 2-Layer Model Fallback: 80% Rules + 20% Graph
            w_rules, w_graph = 0.80, 0.20
            unified_risk_score = (w_rules * rule_score) + (w_graph * graph_score)
        else:
            # Full Fallback to 100% Rules
            unified_risk_score = rule_score

        # Floor Protection: prevent demoting HIGH or CRITICAL rules flags
        if rule_score >= 80 and unified_risk_score < 80:
            unified_risk_score = 80.0
        elif rule_score >= 60 and unified_risk_score < 60:
            unified_risk_score = 60.0

        # Prevent score overflow/underflow
        unified_risk_score = min(max(unified_risk_score, 0.0), 100.0)

        # 5. Action Mapping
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
            "graph_score": graph_score,
            "unified_risk_score": unified_risk_score,
            "risk_level": risk_level,
            "action": action,
            "violations": rule_result.get("violations", []),
            "reasons": rule_result.get("reasons", []),
            "ml_error": ml_error,
            "graph_error": graph_error,
        }


risk_scoring_service = RiskScoringService()
