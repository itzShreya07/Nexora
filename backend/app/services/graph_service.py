# backend/app/services/graph_service.py

import logging
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from app.graph.neo4j_client import neo4j_client
from app.graph.community_detector import detect_shared_identifier_community
from app.graph.mule_detector import detect_mule_behavior
from app.graph.cycle_detector import detect_transaction_cycles
from app.features.graph_features import extract_graph_features
from app.models.transaction import Transaction

logger = logging.getLogger("app.services.graph_service")


class GraphService:
    """
    Service layer encapsulating all Graph Database queries, graph intelligence algorithms,
    and subnetwork graph transformations.
    """

    def get_health(self) -> Dict[str, Any]:
        """
        Returns Neo4j connectivity status and node/relationship statistics.
        """
        is_connected = neo4j_client.verify_connectivity()
        if not is_connected:
            return {
                "status": "offline",
                "connected": False,
                "node_counts": {},
                "relationship_counts": {},
                "message": "Neo4j graph database is unreachable.",
            }

        node_counts = {}
        rel_counts = {}

        try:
            session = neo4j_client.get_session()
            if session:
                with session:
                    # Node counts by label
                    node_res = session.run("MATCH (n) RETURN labels(n)[0] AS label, count(n) AS cnt")
                    for record in node_res:
                        label = record["label"] or "Unlabeled"
                        node_counts[label] = record["cnt"]

                    # Relationship counts by type
                    rel_res = session.run("MATCH ()-[r]->() RETURN type(r) AS rel_type, count(r) AS cnt")
                    for record in rel_res:
                        rel_type = record["rel_type"]
                        rel_counts[rel_type] = record["cnt"]

            return {
                "status": "healthy",
                "connected": True,
                "node_counts": node_counts,
                "relationship_counts": rel_counts,
                "message": "Neo4j graph database connected successfully.",
            }
        except Exception as e:
            logger.warning(f"Error querying Neo4j health statistics: {e}")
            return {
                "status": "degraded",
                "connected": True,
                "node_counts": node_counts,
                "relationship_counts": rel_counts,
                "message": f"Connected but stats query degraded: {e}",
            }

    def get_subnetwork(self, account_id: str, depth: int = 2) -> Dict[str, Any]:
        """
        Retrieves graph neighborhood around an account up to a specified depth (1-3).
        Returns nodes and edges formatted for visual graph canvas components.
        """
        clamped_depth = min(max(depth, 1), 3)

        if not neo4j_client.verify_connectivity():
            return {
                "account_id": account_id,
                "depth": clamped_depth,
                "nodes": [],
                "edges": [],
                "connected": False,
                "message": "Neo4j unavailable",
            }

        nodes_dict = {}
        edges_dict = {}

        try:
            session = neo4j_client.get_session()
            if session:
                with session:
                    # Traversal query using variable depth path matching
                    cypher = f"""
                    MATCH path = (a:Account {{account_id: $account_id}})-[*1..{clamped_depth}]-(n)
                    RETURN path
                    LIMIT 100
                    """
                    results = session.run(cypher, account_id=account_id)

                    for record in results:
                        path = record["path"]
                        for node in path.nodes:
                            n_id = None
                            label = list(node.labels)[0] if node.labels else "Unknown"

                            # Determine primary identifier based on label
                            props = dict(node.items())
                            for k, v in props.items():
                                if hasattr(v, "isoformat"):
                                    props[k] = v.isoformat()
                            
                            if "account_id" in props:
                                n_id = props["account_id"]
                            elif "customer_id" in props:
                                n_id = props["customer_id"]
                            elif "device_id" in props:
                                n_id = props["device_id"]
                            elif "merchant_id" in props:
                                n_id = props["merchant_id"]
                            elif "ip_address" in props:
                                n_id = props["ip_address"]
                            elif "transaction_id" in props:
                                n_id = props["transaction_id"]
                            else:
                                n_id = str(node.id)

                            if n_id not in nodes_dict:
                                nodes_dict[n_id] = {
                                    "id": n_id,
                                    "label": label,
                                    "properties": props,
                                }

                        for rel in path.relationships:
                            # Resolve start and end node IDs
                            start_node = rel.start_node
                            end_node = rel.end_node

                            s_id = start_node.get("account_id") or start_node.get("customer_id") or start_node.get("device_id") or start_node.get("merchant_id") or start_node.get("ip_address") or start_node.get("transaction_id") or str(start_node.id)
                            t_id = end_node.get("account_id") or end_node.get("customer_id") or end_node.get("device_id") or end_node.get("merchant_id") or end_node.get("ip_address") or end_node.get("transaction_id") or str(end_node.id)

                            edge_id = f"rel_{rel.id}"
                            edge_props = dict(rel.items())
                            for k, v in edge_props.items():
                                if hasattr(v, "isoformat"):
                                    edge_props[k] = v.isoformat()
                                    
                            if edge_id not in edges_dict:
                                edges_dict[edge_id] = {
                                    "id": edge_id,
                                    "source": s_id,
                                    "target": t_id,
                                    "type": rel.type,
                                    "properties": edge_props,
                                }

            # Ensure focal account node is included even if isolated
            if account_id not in nodes_dict:
                nodes_dict[account_id] = {
                    "id": account_id,
                    "label": "Account",
                    "properties": {"account_id": account_id},
                }

            return {
                "account_id": account_id,
                "depth": clamped_depth,
                "nodes": list(nodes_dict.values()),
                "edges": list(edges_dict.values()),
                "connected": True,
                "message": f"Successfully retrieved subnetwork with {len(nodes_dict)} nodes and {len(edges_dict)} edges.",
            }

        except Exception as e:
            logger.warning(f"Error building subnetwork for account {account_id}: {e}")
            return {
                "account_id": account_id,
                "depth": clamped_depth,
                "nodes": [{"id": account_id, "label": "Account", "properties": {"account_id": account_id}}],
                "edges": [],
                "connected": True,
                "message": f"Subnetwork traversal degraded: {e}",
            }

    def get_mule_rings(self) -> Dict[str, Any]:
        """
        Retrieves all money mule candidate accounts across the graph.
        """
        if not neo4j_client.verify_connectivity():
            return {"total_mules": 0, "mules": [], "connected": False, "message": "Neo4j unavailable"}

        mules = []
        try:
            session = neo4j_client.get_session()
            if session:
                with session:
                    res = session.run("MATCH (a:Account) RETURN a.account_id AS account_id LIMIT 150")
                    for record in res:
                        acc_id = record["account_id"]
                        if acc_id:
                            m_data = detect_mule_behavior(acc_id)
                            if m_data.get("mule_score", 0.0) >= 30.0:
                                mules.append({
                                    "account_id": acc_id,
                                    "mule_score": m_data["mule_score"],
                                    "is_mule_candidate": m_data["is_mule_candidate"],
                                    "incoming_degree": m_data["incoming_degree"],
                                    "outgoing_degree": m_data["outgoing_degree"],
                                    "total_degree": m_data["total_degree"],
                                    "passthrough_count": m_data["passthrough_count"],
                                    "passthrough_volume": m_data["passthrough_volume"],
                                    "reasons": m_data["reasons"],
                                })

            # Sort mules by score descending
            mules.sort(key=lambda x: x["mule_score"], reverse=True)
            return {"total_mules": len(mules), "mules": mules, "connected": True}

        except Exception as e:
            logger.warning(f"Error querying mule rings: {e}")
            return {"total_mules": 0, "mules": [], "connected": True, "message": str(e)}

    def get_cycles(self) -> Dict[str, Any]:
        """
        Retrieves circular transaction paths across the graph database.
        """
        if not neo4j_client.verify_connectivity():
            return {"total_cycles": 0, "cycles": [], "connected": False, "message": "Neo4j unavailable"}

        cycles = []
        try:
            session = neo4j_client.get_session()
            if session:
                with session:
                    cypher = """
                    MATCH path = (a:Account)-[:INITIATED|SENT_TO*4..10]->(a)
                    RETURN a.account_id AS account_id, length(path)/2 AS cycle_length
                    LIMIT 20
                    """
                    res = session.run(cypher)
                    for record in res:
                        acc_id = record["account_id"]
                        c_length = record["cycle_length"]
                        cycles.append({
                            "account_id": acc_id,
                            "cycle_length": c_length,
                            "detected": True,
                        })

            return {"total_cycles": len(cycles), "cycles": cycles, "connected": True}

        except Exception as e:
            logger.warning(f"Error querying cycles: {e}")
            return {"total_cycles": 0, "cycles": [], "connected": True, "message": str(e)}

    def get_community(self, customer_id: str) -> Dict[str, Any]:
        """
        Retrieves shared identifier community details for a customer.
        """
        comm = detect_shared_identifier_community(customer_id)
        comm["customer_id"] = customer_id
        return comm

    def get_transaction_features(self, db: Session, transaction_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieves extracted graph features for a specific transaction by transaction_id.
        Returns None if transaction is not found in SQL database.
        """
        sql_txn = db.query(Transaction).filter(Transaction.transaction_id == transaction_id).first()
        if not sql_txn:
            return None

        return extract_graph_features(sql_txn)


graph_service = GraphService()
