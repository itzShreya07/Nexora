# run_tests.py

import sys

try:
    print("Running test_amount_rule...")
    from tests.test_rules import test_amount_rule
    test_amount_rule()
    print("Success: test_amount_rule passed.\n")

    print("Running test_hybrid_scoring...")
    from tests.test_risk_engine import (
        test_hybrid_scoring_success,
        test_hybrid_scoring_fallback,
        test_floor_protection_high,
        test_floor_protection_critical,
        test_unified_scoring_drives_case_alert,
        test_unified_scoring_does_not_create_case_for_medium,
    )
    test_hybrid_scoring_success()
    test_hybrid_scoring_fallback()
    test_floor_protection_high()
    test_floor_protection_critical()
    test_unified_scoring_drives_case_alert()
    test_unified_scoring_does_not_create_case_for_medium()
    print("Success: test_hybrid_scoring passed.\n")

    print("Running test_fraud_predictor_inference...")
    from tests.test_fraud_model import test_fraud_predictor_inference
    test_fraud_predictor_inference()
    print("Success: test_fraud_predictor_inference passed.\n")

    print("Running test_root...")
    from tests.test_api import test_root
    test_root()
    print("Success: test_api passed.\n")

    print("ALL TESTS PASSED SUCCESSFULLY!")
    sys.exit(0)

except AssertionError as e:
    print(f"TEST FAILURE: Assertion failed: {e}")
    sys.exit(1)
except Exception as e:
    print(f"TEST FAILURE: Error running tests: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
