# backend/tests/test_module_3_verification.py

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from unittest.mock import patch, MagicMock

from app.graph.community_detector import detect_shared_identifier_community
from app.graph.mule_detector import detect_mule_behavior
from app.graph.cycle_detector import detect_transaction_cycles
from app.features.graph_features import (
    extract_graph_features,
    get_shared_device_count,
    get_shared_ip_count,
    get_community_info,
    get_degree_metrics,
    get_cycle_metrics,
    get_mule_score,
    calculate_graph_risk_score,
)

logger = logging.getLogger("test_module_3")


def run_module_3_verifications():
    print("\n=======================================================")
    print("MODULE 3 VERIFICATION SUITE (Graph Features & Intelligence)")
    print("=======================================================\n")

    # 1. Test Feature Extraction with Mocked Neo4j Graph Data
    print("[Check 1] Testing graph algorithm outputs with active Neo4j mocks...")
    mock_session = MagicMock()

    # Mock single results for Community, Mule, and Cycle Cypher queries
    mock_dev_result = {"shared_devices": 2, "other_cust_ids": ["CUST_A", "CUST_B"]}
    mock_ip_result = {"shared_ips": 1, "other_cust_ids": ["CUST_B"]}
    mock_inc_result = {"incoming_degree": 4, "incoming_txns": 10, "incoming_vol": 150000.0}
    mock_out_result = {"outgoing_degree": 4, "outgoing_txns": 8, "outgoing_vol": 140000.0}
    mock_pt_result = {"pt_count": 2, "pt_volume": 90000.0}
    mock_cycle_result = {"cycle_len": 3, "cycle_cnt": 1}

    def mock_run_side_effect(cypher, **kwargs):
        mock_record = MagicMock()
        cypher_str = str(cypher)
        if "USES_DEVICE" in cypher_str:
            mock_record.single.return_value = mock_dev_result
        elif "USES_IP" in cypher_str:
            mock_record.single.return_value = mock_ip_result
        elif "SENT_TO" in cypher_str and "incoming_degree" in cypher_str:
            mock_record.single.return_value = mock_inc_result
        elif "SENT_TO" in cypher_str and "outgoing_degree" in cypher_str:
            mock_record.single.return_value = mock_out_result
        elif "passthrough" in cypher_str or "pt_count" in cypher_str:
            mock_record.single.return_value = mock_pt_result
        elif "INITIATED|SENT_TO" in cypher_str or "cycle_len" in cypher_str:
            mock_record.single.return_value = mock_cycle_result
        else:
            mock_record.single.return_value = None
        return mock_record

    mock_session.run.side_effect = mock_run_side_effect

    with patch("app.graph.neo4j_client.neo4j_client.get_session", return_value=mock_session):
        # Community Detection
        comm = detect_shared_identifier_community("CUST_TEST_01")
        assert comm["shared_device_count"] == 2
        assert comm["shared_ip_count"] == 1
        assert comm["connected_customers_count"] == 2
        assert comm["community_size"] == 3
        print("PASS: Community Detection algorithm correctly aggregated shared devices, IPs & community size.")

        # Mule Detection
        mule = detect_mule_behavior("ACC_TEST_01")
        assert mule["incoming_degree"] == 4
        assert mule["outgoing_degree"] == 4
        assert mule["passthrough_count"] == 2
        assert mule["mule_score"] >= 80.0
        assert mule["is_mule_candidate"] is True
        print("PASS: Mule Detection algorithm correctly identified fan-in/fan-out & pass-through flow.")

        # Cycle Detection
        cycles = detect_transaction_cycles("ACC_TEST_01")
        assert cycles["cycle_detected"] is True
        assert cycles["cycle_length"] == 3
        print("PASS: Cycle Detection algorithm correctly identified circular transaction paths.")

        # Master Graph Feature Extraction
        txn_payload = {"customer_id": "CUST_TEST_01", "account_id": "ACC_TEST_01"}
        g_features = extract_graph_features(txn_payload)
        assert g_features["shared_device_count"] == 2
        assert g_features["shared_ip_count"] == 1
        assert g_features["incoming_degree"] == 4
        assert g_features["outgoing_degree"] == 4
        assert g_features["degree_centrality"] == 8
        assert g_features["cycle_detected"] == 1
        assert g_features["cycle_length"] == 3
        assert g_features["mule_score"] >= 80.0
        assert g_features["graph_score"] > 50.0
        print("PASS: Master extract_graph_features aggregated all individual graph metrics cleanly.")

    # 2. Test Safe Default Fallbacks when Neo4j is Offline
    print("\n[Check 2] Verifying safe default fallbacks when Neo4j is offline/unavailable...")
    with patch("app.graph.neo4j_client.neo4j_client.get_session", return_value=None):
        fallback_features = extract_graph_features({"customer_id": "CUST_OFFLINE", "account_id": "ACC_OFFLINE"})
        assert fallback_features["shared_device_count"] == 0
        assert fallback_features["shared_ip_count"] == 0
        assert fallback_features["community_id"] is None
        assert fallback_features["community_size"] == 1
        assert fallback_features["degree_centrality"] == 0
        assert fallback_features["incoming_degree"] == 0
        assert fallback_features["outgoing_degree"] == 0
        assert fallback_features["cycle_detected"] == 0
        assert fallback_features["cycle_length"] == 0
        assert fallback_features["mule_score"] == 0.0
        assert fallback_features["graph_score"] == 0.0
        print("PASS: All graph feature extractors returned safe default values (0 / False / None) when offline.")

    # 3. Test Direct Helper Extractor Functions
    print("\n[Check 3] Verifying individual feature helper functions...")
    sample_feat_dict = {
        "mule_score": 60.0,
        "shared_device_count": 1,
        "shared_ip_count": 1,
        "cycle_detected": True,
    }
    calc_score = calculate_graph_risk_score(sample_feat_dict)
    # formula: 60 * 0.5 (30) + 15 + 10 + 30 = 85.0
    assert calc_score == 85.0
    print("PASS: calculate_graph_risk_score formula produced expected score (85.0).")

    print("\n=======================================================")
    print("ALL MODULE 3 VERIFICATION CHECKS PASSED (100%)")
    print("=======================================================\n")


if __name__ == "__main__":
    run_module_3_verifications()
