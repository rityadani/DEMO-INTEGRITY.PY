import requests
import time
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ORCHESTRATOR_URL = os.getenv('ORCHESTRATOR_URL', 'http://localhost:8080')
RL_BRAIN_URL = os.getenv('RL_BRAIN_URL', 'http://localhost:5000')

def poll_runtime():
    """Poll orchestrator for runtime signals and send to RL brain"""
    while True:
        try:
            # Get runtime state from orchestrator
            response = requests.get(f"{ORCHESTRATOR_URL}/runtime/state", timeout=5)
            if response.status_code == 200:
                runtime_state = response.json()
                logger.info(f"Runtime state: {runtime_state}")
                
                # Send to RL brain for decision
                decision_response = requests.post(
                    f"{RL_BRAIN_URL}/api/decide",
                    json=runtime_state,
                    timeout=5
                )
                
                if decision_response.status_code == 200:
                    decision = decision_response.json()
                    logger.info(f"RL Decision: {decision['action']} ({decision['reason']})")
                    
                    # Send decision back to orchestrator
                    requests.post(
                        f"{ORCHESTRATOR_URL}/runtime/action",
                        json={'action': decision['action'], 'metadata': decision},
                        timeout=5
                    )
                    logger.info(f"Action sent to orchestrator: {decision['action']}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Connection error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
        
        time.sleep(5)  # Poll every 5 seconds

if __name__ == '__main__':
    logger.info(f"Starting runtime integration | Orchestrator: {ORCHESTRATOR_URL} | RL Brain: {RL_BRAIN_URL}")
    poll_runtime()
