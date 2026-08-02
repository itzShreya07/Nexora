# backend/app/graph/community_detector.py

import logging
from typing import Any, Dict, List, Optional
from app.graph.neo4j_client import neo4j_client

logger = logging.getLogger("app.graph.community_detector")


def detect_shared_identifier_community(customer_id: str) -> Dict[str, Any]:
    """
    Detects shared device and shared IP communities for a customer.
    
    Returns:
        Dict containing:
        - shared_device_count (int)
        - shared_ip_count (int)
        - connected_customers_count (int)
        - community_id (Optional[str])
        - community_size (int)
        - connected_customer_ids (List[str])
    """
    default_response = {
        "shared_device_count": 0,
        "shared_ip_count": 0,
        "connected_customers_count": 0,
        "community_id": None,
        "community_size": 1,
        "connected_customer_ids": [],
    }

    if not customer_id:
        return default_response

    try:
        session = neo4j_client.get_session()
        if session is None:
            return default_response

        with session:
            # 1. Query Shared Devices
            dev_cypher = """
            MATCH (c:Customer {customer_id: $customer_id})-[:USES_DEVICE]->(d:Device)<-[:USES_DEVICE]-(other:Customer)
            WHERE other.customer_id <> $customer_id
            RETURN count(DISTINCT d) AS shared_devices, collect(DISTINCT other.customer_id) AS other_cust_ids
            """
            dev_result = session.run(dev_cypher, customer_id=customer_id).single()
            shared_device_count = dev_result["shared_devices"] if dev_result else 0
            dev_cust_ids = dev_result["other_cust_ids"] if dev_result else []

            # 2. Query Shared IPs
            ip_cypher = """
            MATCH (c:Customer {customer_id: $customer_id})-[:USES_IP]->(ip:IPAddress)<-[:USES_IP]-(other:Customer)
            WHERE other.customer_id <> $customer_id
            RETURN count(DISTINCT ip) AS shared_ips, collect(DISTINCT other.customer_id) AS other_cust_ids
            """
            ip_result = session.run(ip_cypher, customer_id=customer_id).single()
            shared_ip_count = ip_result["shared_ips"] if ip_result else 0
            ip_cust_ids = ip_result["other_cust_ids"] if ip_result else []

            connected_custs = sorted(list(set(dev_cust_ids + ip_cust_ids)))
            connected_customers_count = len(connected_custs)
            community_size = connected_customers_count + 1

            # Deterministic community ID generation (e.g. COMM_<lowest_customer_id>)
            all_community_members = sorted([customer_id] + connected_custs)
            community_id = f"COMM_{all_community_members[0]}" if connected_customers_count > 0 else None

            return {
                "shared_device_count": shared_device_count,
                "shared_ip_count": shared_ip_count,
                "connected_customers_count": connected_customers_count,
                "community_id": community_id,
                "community_size": community_size,
                "connected_customer_ids": connected_custs,
            }

    except Exception as e:
        logger.warning(f"Error executing community detection for customer {customer_id}: {e}")
        return default_response
