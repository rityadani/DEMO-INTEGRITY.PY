import requests
import time
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ORCHESTRATOR_URL = os.getenv('ORCHESTRATOR_URL', 'http://localhost:8080')
RL_BRAIN_URL = os.getenv('RL_BRAIN_URL', 'http://localhost:5000')

def poll_runtime():
    while True:
        try:
            response = requests.get(f"{ORCHESTRATOR_URL}/runtime/state", timeout=5)
            if response.status_code == 200:
                runtime_state = response.json()
                logger.info(f"Runtime state: {runtime_state}")
                
                decision_response = requests.post(
                    f"{RL_BRAIN_URL}/api/decide",
                    json=runtime_state,
                    timeout=5
                )
                
                if decision_response.status_code == 200:
                    decision = decision_response.json()
                    logger.info(f"RL Decision: {decision['action']} (confidence={decision.get('confidence', 0)})")
                    
                    # GAP 5 FIX: Send action and verify execution
                    action_response = requests.post(
                        f"{ORCHESTRATOR_URL}/runtime/action",
                        json={'action': decision['action'], 'metadata': decision},
                        timeout=5
                    )
                    
                    if action_response.status_code == 200:
                        result = action_response.json()
                        logger.info(f"Action executed: {result}")
                        
                        # GAP 5 FIX: Auto-feedback based on execution result
                        if result.get('success'):
                            reward = 10
                            logger.info(f"Action succeeded, sending positive feedback")
                        else:
                            reward = -10
                            logger.warning(f"Action failed, sending negative feedback")
                        
                        # Send feedback to RL brain
                        requests.post(
                            f"{RL_BRAIN_URL}/api/feedback",
                            json={
                                'state': runtime_state,
                                'action': decision['action'],
                                'reward': reward,
                                'next_state': result.get('next_state', runtime_state)
                            },
                            timeout=5
                        )
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Connection error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
        
        time.sleep(5)

if __name__ == '__main__':
    logger.info(f"Starting runtime integration | Orchestrator: {ORCHESTRATOR_URL} | RL Brain: {RL_BRAIN_URL}")
    poll_runtime()
