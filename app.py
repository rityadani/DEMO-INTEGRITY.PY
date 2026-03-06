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
        self.alpha = 0.1
        self.gamma = 0.9
        self.epsilon = 0.1
        self.learning_enabled = (env == 'DEV')
        
        # GAP 1 FIX: Environment-specific action filtering
        self.all_actions = ['restart', 'scale_up', 'scale_down', 'noop', 'alert']
        self.prod_safe_actions = ['restart', 'noop', 'alert']  # No scaling in PROD
        self.actions = self.prod_safe_actions if env == 'PROD' else self.all_actions
        
        # GAP 6 FIX: Action rate limiting (cooldown)
        self.last_action_time = {}
        self.action_cooldown = {'restart': 60, 'scale_up': 30, 'scale_down': 30}  # seconds
        
        logger.info(f"RL Brain initialized | ENV={env} | Learning={self.learning_enabled} | Actions={self.actions}")
    
    def _get_state_key(self, state):
        # GAP 3 FIX: Bucket states to prevent explosion
        status = state.get('status', 'unknown')
        cpu = self._bucket(state.get('cpu', 0))
        memory = self._bucket(state.get('memory', 0))
        return f"{status}_{cpu}_{memory}"
    
    def _bucket(self, value):
        # Bucket into ranges: 0-20, 20-40, 40-60, 60-80, 80-100
        if value < 20: return 'low'
        if value < 40: return 'med_low'
        if value < 60: return 'med'
        if value < 80: return 'med_high'
        return 'high'
    
    def _init_state(self, state_key):
        if state_key not in self.q_table:
            self.q_table[state_key] = {action: 0.0 for action in self.actions}
    
    def decide(self, runtime_state):
        state_key = self._get_state_key(runtime_state)
        self._init_state(state_key)
        
        # Environment-based decision logic
        if self.env == 'PROD':
            action = self._safe_action(runtime_state)
            confidence = 1.0
            reason = "frozen_policy"
        elif self.env == 'STAGE':
            action = max(self.q_table[state_key], key=self.q_table[state_key].get)
            confidence = self._get_confidence(state_key, action)
            reason = "deterministic"
        else:
            # DEV: epsilon-greedy with cooldown check
            import random
            if random.random() < self.epsilon:
                action = random.choice(self.actions)
                reason = "exploration"
            else:
                action = max(self.q_table[state_key], key=self.q_table[state_key].get)
                reason = "exploitation"
            confidence = self._get_confidence(state_key, action)
        
        # GAP 6 FIX: Check cooldown before returning
        if not self._check_cooldown(action):
            logger.warning(f"Action {action} on cooldown, falling back to noop")
            action = 'noop'
            reason = 'cooldown_override'
            confidence = 1.0
        
        self._record_action(action)
        logger.info(f"{self.env} decision ({reason}): {action} | confidence={confidence:.2f}")
        return action, reason, confidence
    
    def _get_confidence(self, state_key, action):
        # GAP 4 FIX: Confidence score based on Q-value spread
        q_values = list(self.q_table[state_key].values())
        if max(q_values) == min(q_values):
            return 0.5  # No learning yet
        max_q = self.q_table[state_key][action]
        q_range = max(q_values) - min(q_values)
        return min(1.0, (max_q - min(q_values)) / q_range if q_range > 0 else 0.5)
    
    def _check_cooldown(self, action):
        # GAP 6 FIX: Rate limiting
        if action not in self.action_cooldown:
            return True
        import time
        now = time.time()
        last_time = self.last_action_time.get(action, 0)
        return (now - last_time) >= self.action_cooldown[action]
    
    def _record_action(self, action):
        import time
        self.last_action_time[action] = time.time()
    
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
        
        action, reason, confidence = rl_brain.decide(runtime_state)
        
        response = {
            'action': action,
            'reason': reason,
            'confidence': confidence,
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
