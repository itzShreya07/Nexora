# backend/app/graph/mule_detector.py

import logging
from typing import Any, Dict
from app.graph.neo4j_client import neo4j_client

logger = logging.getLogger("app.graph.mule_detector")


def detect_mule_behavior(account_id: str) -> Dict[str, Any]:
    """
    Detects money mule activity for an account by querying incoming/outgoing degree 
    centrality, fan-in/fan-out patterns, and rapid pass-through fund transfers.
    
    Returns:
        Dict containing:
        - mule_score (float, 0.0 to 100.0)
        - is_mule_candidate (bool)
        - incoming_degree (int)
        - outgoing_degree (int)
        - total_degree (int)
        - passthrough_count (int)
        - passthrough_volume (float)
        - reasons (list)
    """
    default_response = {
        "mule_score": 0.0,
        "is_mule_candidate": False,
        "incoming_degree": 0,
        "outgoing_degree": 0,
        "total_degree": 0,
        "passthrough_count": 0,
        "passthrough_volume": 0.0,
        "reasons": [],
    }

    if not account_id:
        return default_response

    try:
        session = neo4j_client.get_session()
        if session is None:
            return default_response

        with session:
            # 1. Incoming degree (Fan-In)
            inc_cypher = """
            MATCH (src:Account)-[:INITIATED]->(t:Transaction)-[:SENT_TO]->(a:Account {account_id: $account_id})
            WHERE src.account_id <> $account_id
            RETURN count(DISTINCT src) AS incoming_degree, count(t) AS incoming_txns, sum(t.amount) AS incoming_vol
            """
            inc_res = session.run(inc_cypher, account_id=account_id).single()
            incoming_degree = inc_res["incoming_degree"] if inc_res else 0
            incoming_vol = float(inc_res["incoming_vol"] or 0.0) if inc_res else 0.0

            # 2. Outgoing degree (Fan-Out)
            out_cypher = """
            MATCH (a:Account {account_id: $account_id})-[:INITIATED]->(t:Transaction)-[:SENT_TO]->(dest:Account)
            WHERE dest.account_id <> $account_id
            RETURN count(DISTINCT dest) AS outgoing_degree, count(t) AS outgoing_txns, sum(t.amount) AS outgoing_vol
            """
            out_res = session.run(out_cypher, account_id=account_id).single()
            outgoing_degree = out_res["outgoing_degree"] if out_res else 0
            outgoing_vol = float(out_res["outgoing_vol"] or 0.0) if out_res else 0.0

            # 3. Rapid Pass-Through Check
            # Incoming transaction followed by outgoing transaction >= 70% amount
            passthrough_cypher = """
            MATCH (src:Account)-[:INITIATED]->(t1:Transaction)-[:SENT_TO]->(mule:Account {account_id: $account_id})-[:INITIATED]->(t2:Transaction)-[:SENT_TO]->(dest:Account)
            WHERE t2.timestamp >= t1.timestamp 
              AND t2.amount >= (t1.amount * 0.70)
            RETURN count(t2) AS pt_count, sum(t2.amount) AS pt_volume
            """
            pt_res = session.run(passthrough_cypher, account_id=account_id).single()
            pt_count = pt_res["pt_count"] if pt_res else 0
            pt_volume = float(pt_res["pt_volume"] or 0.0) if pt_res else 0.0

            # 4. Calculate Mule Score (0.0 to 100.0)
            mule_score = 0.0
            reasons = []

            if incoming_degree >= 3 and outgoing_degree >= 3:
                mule_score += 35.0
                reasons.append(f"High Fan-In ({incoming_degree} sources) and Fan-Out ({outgoing_degree} destinations)")
            elif incoming_degree >= 2 or outgoing_degree >= 2:
                mule_score += 15.0
                reasons.append("Moderate multi-party transaction activity")

            if pt_count > 0:
                mule_score += 45.0
                reasons.append(f"Rapid pass-through funds flow detected ({pt_count} occurrences, volume ₹{pt_volume:.2f})")

            # High turnover velocity ratio check
            if incoming_vol > 0 and outgoing_vol > 0:
                turnover_ratio = min(outgoing_vol, incoming_vol) / max(outgoing_vol, incoming_vol)
                if turnover_ratio >= 0.85:
                    mule_score += 20.0
                    reasons.append("Near-equal inbound/outbound volume match (>85% velocity ratio)")

            mule_score = min(100.0, max(0.0, mule_score))
            is_mule_candidate = mule_score >= 50.0

            return {
                "mule_score": mule_score,
                "is_mule_candidate": is_mule_candidate,
                "incoming_degree": incoming_degree,
                "outgoing_degree": outgoing_degree,
                "total_degree": incoming_degree + outgoing_degree,
                "passthrough_count": pt_count,
                "passthrough_volume": pt_volume,
                "reasons": reasons,
            }

    except Exception as e:
        logger.warning(f"Error executing mule detection for account {account_id}: {e}")
        return default_response
