# backend/app/graph/cycle_detector.py

import logging
from typing import Any, Dict, List
from app.graph.neo4j_client import neo4j_client

logger = logging.getLogger("app.graph.cycle_detector")


def detect_transaction_cycles(account_id: str) -> Dict[str, Any]:
    """
    Detects circular transaction paths (A -> B -> ... -> A) starting and ending at account_id.
    
    Returns:
        Dict containing:
        - cycle_detected (bool)
        - cycle_length (int)
        - cycle_count (int)
        - cycles (List[Dict])
    """
    default_response = {
        "cycle_detected": False,
        "cycle_length": 0,
        "cycle_count": 0,
        "cycles": [],
    }

    if not account_id:
        return default_response

    try:
        session = neo4j_client.get_session()
        if session is None:
            return default_response

        with session:
            # Query for paths starting from account_id through INITIATED/SENT_TO relationships back to account_id
            cycle_cypher = """
            MATCH path = (a:Account {account_id: $account_id})-[:INITIATED|SENT_TO*4..10]->(a)
            RETURN length(path) / 2 AS cycle_len, count(path) AS cycle_cnt
            LIMIT 5
            """
            result = session.run(cycle_cypher, account_id=account_id).single()

            if result and result["cycle_cnt"] > 0:
                cycle_len = int(result["cycle_len"])
                cycle_cnt = int(result["cycle_cnt"])
                return {
                    "cycle_detected": True,
                    "cycle_length": cycle_len,
                    "cycle_count": cycle_cnt,
                    "cycles": [{"length": cycle_len, "count": cycle_cnt}],
                }

            return default_response

    except Exception as e:
        logger.warning(f"Error executing cycle detection for account {account_id}: {e}")
        return default_response
