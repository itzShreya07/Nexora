# backend/app/features/graph_features.py

import logging
from typing import Any, Dict, Optional, Tuple

from app.graph.community_detector import detect_shared_identifier_community
from app.graph.mule_detector import detect_mule_behavior
from app.graph.cycle_detector import detect_transaction_cycles

logger = logging.getLogger("app.features.graph_features")


def get_shared_device_count(customer_id: str) -> int:
    """
    Returns the number of devices used by this customer that are also used by other customers.
    """
    comm = detect_shared_identifier_community(customer_id)
    return comm.get("shared_device_count", 0)


def get_shared_ip_count(customer_id: str) -> int:
    """
    Returns the number of IP addresses used by this customer that are also used by other customers.
    """
    comm = detect_shared_identifier_community(customer_id)
    return comm.get("shared_ip_count", 0)


def get_community_info(customer_id: str) -> Tuple[Optional[str], int]:
    """
    Returns (community_id, community_size) for a customer.
    """
    comm = detect_shared_identifier_community(customer_id)
    return comm.get("community_id"), comm.get("community_size", 1)


def get_degree_metrics(account_id: str) -> Dict[str, int]:
    """
    Returns dictionary with incoming_degree, outgoing_degree, and total degree_centrality for an account.
    """
    mule_data = detect_mule_behavior(account_id)
    inc = mule_data.get("incoming_degree", 0)
    out = mule_data.get("outgoing_degree", 0)
    return {
        "incoming_degree": inc,
        "outgoing_degree": out,
        "degree_centrality": inc + out,
    }


def get_cycle_metrics(account_id: str) -> Tuple[bool, int]:
    """
    Returns (cycle_detected, cycle_length) for an account.
    """
    cycle_data = detect_transaction_cycles(account_id)
    return cycle_data.get("cycle_detected", False), cycle_data.get("cycle_length", 0)


def get_mule_score(account_id: str) -> float:
    """
    Returns normalized mule risk score (0.0 to 100.0) for an account.
    """
    mule_data = detect_mule_behavior(account_id)
    return mule_data.get("mule_score", 0.0)


def calculate_graph_risk_score(features: Dict[str, Any]) -> float:
    """
    Calculates unified graph_score (0.0 to 100.0) based on extracted graph features.
    
    Formula:
      graph_score = min(100.0, (mule_score * 0.5) + (shared_device_count * 15.0) + (shared_ip_count * 10.0) + (cycle_score))
    """
    m_score = float(features.get("mule_score", 0.0))
    dev_count = int(features.get("shared_device_count", 0))
    ip_count = int(features.get("shared_ip_count", 0))
    cycle_det = bool(features.get("cycle_detected", False))

    device_score = min(30.0, dev_count * 15.0)
    ip_score = min(20.0, ip_count * 10.0)
    cycle_score = 30.0 if cycle_det else 0.0

    raw_score = (m_score * 0.5) + device_score + ip_score + cycle_score
    return float(min(100.0, max(0.0, raw_score)))


def extract_graph_features(transaction_data: Any) -> Dict[str, Any]:
    """
    Master graph feature extractor for a transaction or dict payload.
    
    Returns safe default feature dict if graph query fails or Neo4j is offline.
    """
    default_features = {
        "shared_device_count": 0,
        "shared_ip_count": 0,
        "community_id": None,
        "community_size": 1,
        "degree_centrality": 0,
        "incoming_degree": 0,
        "outgoing_degree": 0,
        "cycle_detected": 0,
        "cycle_length": 0,
        "mule_score": 0.0,
        "graph_score": 0.0,
    }

    try:
        # Extract identifiers from ORM model or Dict
        if isinstance(transaction_data, dict):
            customer_id = transaction_data.get("customer_id")
            account_id = transaction_data.get("account_id")
        else:
            customer_id = getattr(transaction_data, "customer_id", None)
            account_id = getattr(transaction_data, "account_id", None)

        if not customer_id and not account_id:
            return default_features

        # 1. Community features
        comm_data = detect_shared_identifier_community(customer_id) if customer_id else {}
        shared_dev = comm_data.get("shared_device_count", 0)
        shared_ip = comm_data.get("shared_ip_count", 0)
        c_id = comm_data.get("community_id")
        c_size = comm_data.get("community_size", 1)

        # 2. Mule features & degree centrality
        mule_data = detect_mule_behavior(account_id) if account_id else {}
        m_score = mule_data.get("mule_score", 0.0)
        inc_deg = mule_data.get("incoming_degree", 0)
        out_deg = mule_data.get("outgoing_degree", 0)
        deg_centrality = inc_deg + out_deg

        # 3. Cycle features
        cycle_data = detect_transaction_cycles(account_id) if account_id else {}
        c_detected = 1 if cycle_data.get("cycle_detected", False) else 0
        c_length = cycle_data.get("cycle_length", 0)

        extracted = {
            "shared_device_count": shared_dev,
            "shared_ip_count": shared_ip,
            "community_id": c_id,
            "community_size": c_size,
            "degree_centrality": deg_centrality,
            "incoming_degree": inc_deg,
            "outgoing_degree": out_deg,
            "cycle_detected": c_detected,
            "cycle_length": c_length,
            "mule_score": float(m_score),
        }

        # 4. Composite Graph Score
        extracted["graph_score"] = calculate_graph_risk_score(extracted)
        return extracted

    except Exception as e:
        logger.warning(f"Failed to extract graph features: {e}")
        return default_features
