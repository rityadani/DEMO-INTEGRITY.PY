import requests
import json
import time

RL_BRAIN_URL = "http://localhost:5000"

def test_status():
    print("\n=== Testing /api/status ===")
    response = requests.get(f"{RL_BRAIN_URL}/api/status")
    print(json.dumps(response.json(), indent=2))

def test_crash_scenario():
    print("\n=== Testing CRASH scenario ===")
    state = {"status": "crashed", "cpu": 50, "memory": 60}
    response = requests.post(f"{RL_BRAIN_URL}/api/decide", json=state)
    decision = response.json()
    print(f"State: {state}")
    print(f"Decision: {decision['action']} ({decision['reason']})")
    assert decision['action'] in ['restart', 'alert'], "Expected restart or alert for crash"
    return state, decision

def test_overload_scenario():
    print("\n=== Testing OVERLOAD scenario ===")
    state = {"status": "running", "cpu": 85, "memory": 90}
    response = requests.post(f"{RL_BRAIN_URL}/api/decide", json=state)
    decision = response.json()
    print(f"State: {state}")
    print(f"Decision: {decision['action']} ({decision['reason']})")
    return state, decision

def test_healthy_scenario():
    print("\n=== Testing HEALTHY scenario ===")
    state = {"status": "running", "cpu": 30, "memory": 40}
    response = requests.post(f"{RL_BRAIN_URL}/api/decide", json=state)
    decision = response.json()
    print(f"State: {state}")
    print(f"Decision: {decision['action']} ({decision['reason']})")
    return state, decision

def test_learning():
    print("\n=== Testing LEARNING (DEV only) ===")
    state = {"status": "running", "cpu": 70, "memory": 60}
    action = "scale_up"
    reward = 10
    next_state = {"status": "running", "cpu": 50, "memory": 55}
    
    feedback_data = {
        "state": state,
        "action": action,
        "reward": reward,
        "next_state": next_state
    }
    
    response = requests.post(f"{RL_BRAIN_URL}/api/feedback", json=feedback_data)
    result = response.json()
    print(f"Feedback: {result}")
    print(f"Learning enabled: {result['learning_enabled']}")
    
    # Check Q-table
    q_response = requests.get(f"{RL_BRAIN_URL}/api/q-table")
    q_data = q_response.json()
    print(f"Q-table size: {len(q_data['q_table'])} states")

def run_all_tests():
    print("=" * 60)
    print("LIVE RL DECISION BRAIN - INTEGRATION TEST")
    print("=" * 60)
    
    try:
        test_status()
        test_crash_scenario()
        test_overload_scenario()
        test_healthy_scenario()
        test_learning()
        
        print("\n" + "=" * 60)
        print("ALL TESTS PASSED ✓")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        raise

if __name__ == '__main__':
    run_all_tests()
