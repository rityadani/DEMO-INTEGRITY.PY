import os
import json
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

# Environment-based autonomy gating
ENV = os.getenv('ENVIRONMENT', 'DEV').upper()
ORCHESTRATOR_URL = os.getenv('ORCHESTRATOR_URL', 'http://localhost:8080')

# Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

# RL Brain - Q-Learning
class RLDecisionBrain:
    def __init__(self, env):
        self.env = env
        self.q_table = {}
        self.alpha = 0.1  # learning rate
        self.gamma = 0.9  # discount factor
        self.epsilon = 0.1  # exploration rate
        self.actions = ['restart', 'scale_up', 'scale_down', 'noop', 'alert']
        self.learning_enabled = (env == 'DEV')
        logger.info(f"RL Brain initialized | ENV={env} | Learning={self.learning_enabled}")
    
    def _get_state_key(self, state):
        return f"{state.get('status', 'unknown')}_{state.get('cpu', 0)}_{state.get('memory', 0)}"
    
    def _init_state(self, state_key):
        if state_key not in self.q_table:
            self.q_table[state_key] = {action: 0.0 for action in self.actions}
    
    def decide(self, runtime_state):
        state_key = self._get_state_key(runtime_state)
        self._init_state(state_key)
        
        # Environment-based decision logic
        if self.env == 'PROD':
            # PROD: frozen, only safe actions
            action = self._safe_action(runtime_state)
            logger.info(f"PROD decision (frozen): {action}")
            return action, "frozen_policy"
        
        if self.env == 'STAGE':
            # STAGE: deterministic, no exploration
            action = max(self.q_table[state_key], key=self.q_table[state_key].get)
            logger.info(f"STAGE decision (deterministic): {action}")
            return action, "deterministic"
        
        # DEV: learning enabled, epsilon-greedy
        import random
        if random.random() < self.epsilon:
            action = random.choice(self.actions)
            reason = "exploration"
        else:
            action = max(self.q_table[state_key], key=self.q_table[state_key].get)
            reason = "exploitation"
        
        logger.info(f"DEV decision ({reason}): {action} | Q-values: {self.q_table[state_key]}")
        return action, reason
    
    def learn(self, state, action, reward, next_state):
        if not self.learning_enabled:
            logger.warning(f"Learning blocked in {self.env}")
            return False
        
        state_key = self._get_state_key(state)
        next_state_key = self._get_state_key(next_state)
        self._init_state(state_key)
        self._init_state(next_state_key)
        
        old_q = self.q_table[state_key][action]
        max_next_q = max(self.q_table[next_state_key].values())
        new_q = old_q + self.alpha * (reward + self.gamma * max_next_q - old_q)
        self.q_table[state_key][action] = new_q
        
        logger.info(f"Learning update | State={state_key} | Action={action} | Reward={reward} | Q: {old_q:.2f} -> {new_q:.2f}")
        return True
    
    def _safe_action(self, state):
        status = state.get('status', 'unknown')
        cpu = state.get('cpu', 0)
        memory = state.get('memory', 0)
        
        if status == 'crashed':
            return 'restart'
        if cpu > 80 or memory > 80:
            return 'alert'
        return 'noop'
    
    def get_stats(self):
        return {
            'environment': self.env,
            'learning_enabled': self.learning_enabled,
            'q_table_size': len(self.q_table),
            'actions': self.actions
        }

# Initialize RL Brain
rl_brain = RLDecisionBrain(ENV)

@app.route('/api/status', methods=['GET'])
def status():
    return jsonify({
        'status': 'live',
        'timestamp': datetime.utcnow().isoformat(),
        'rl_stats': rl_brain.get_stats()
    })

@app.route('/api/decide', methods=['POST'])
def decide():
    try:
        runtime_state = request.json
        logger.info(f"Received runtime state: {runtime_state}")
        
        if not runtime_state:
            return jsonify({'error': 'No runtime state provided'}), 400
        
        action, reason = rl_brain.decide(runtime_state)
        
        response = {
            'action': action,
            'reason': reason,
            'environment': ENV,
            'timestamp': datetime.utcnow().isoformat(),
            'state_received': runtime_state
        }
        
        logger.info(f"Decision made: {action} ({reason})")
        return jsonify(response)
    
    except Exception as e:
        logger.error(f"Decision error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/feedback', methods=['POST'])
def feedback():
    try:
        data = request.json
        state = data.get('state')
        action = data.get('action')
        reward = data.get('reward', 0)
        next_state = data.get('next_state', state)
        
        if not all([state, action]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        learned = rl_brain.learn(state, action, reward, next_state)
        
        return jsonify({
            'learned': learned,
            'environment': ENV,
            'learning_enabled': rl_brain.learning_enabled,
            'timestamp': datetime.utcnow().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Feedback error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/q-table', methods=['GET'])
def get_q_table():
    return jsonify({
        'q_table': rl_brain.q_table,
        'environment': ENV,
        'learning_enabled': rl_brain.learning_enabled
    })

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
