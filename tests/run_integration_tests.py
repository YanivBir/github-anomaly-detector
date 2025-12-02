"""Run all webhook integration tests"""
import sys
sys.path.insert(0, '..')

from test_webhook_integration import (
    test_push_event_suspicious,
    test_team_event_suspicious,
    test_repo_created_and_deleted_quick,
    test_unknown_event_ignored
)

def run_all_tests():
    print("Running integration tests...\n")
    
    tests = [
        ("Push Event Suspicious", test_push_event_suspicious),
        ("Team Event Suspicious", test_team_event_suspicious),
        ("Repo Created and Deleted Quick", test_repo_created_and_deleted_quick),
        ("Unknown Event Ignored", test_unknown_event_ignored),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            print(f"Testing: {name}...", end=" ")
            test_func()
            print("✓ PASSED")
            passed += 1
        except Exception as e:
            print(f"✗ FAILED: {e}")
            failed += 1
    
    print(f"\n{'='*50}")
    print(f"Results: {passed} passed, {failed} failed")
    print(f"{'='*50}")
    
    return failed == 0

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

