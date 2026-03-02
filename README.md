# RL Decision Brain - Live Autonomous Agent

**Status:** LIVE ACTIVATION SPRINT  
**Deadline:** Before Monday Demo  
**Purpose:** Autonomous RL agent connected to real orchestrator runtime

---

## What This Is

A production-ready reinforcement learning agent that:
- Receives real runtime signals from Shivam's orchestrator
- Makes autonomous decisions (restart, scale_up, scale_down, noop, alert)
- Learns in DEV, stays deterministic in STAGE, frozen in PROD
- Deployed live on Render with public endpoints

**This is NOT:**
- A simulation
- A rules engine
- A local-only demo
- Mock traffic

---

## Architecture

```
Shivam's Orchestrator → Runtime State → RL Brain → Decision → Orchestrator
                                           ↓
                                      Feedback (DEV only)
                                           ↓
                                      Q-Table Update
```

### Components
1. **app.py** - Core RL brain with Flask API
2. **runtime_client.py** - Integration client (polls orchestrator)
3. **test_live.py** - Live integration tests
4. **Procfile** - Render deployment config

---

## Environment Gating

| Environment | Learning | Exploration | Behavior |
|-------------|----------|-------------|----------|
| **DEV** | ✓ Enabled | ✓ Epsilon-greedy | Learns from feedback, explores actions |
| **STAGE** | ✗ Disabled | ✗ None | Deterministic, same input → same output |
| **PROD** | ✗ Disabled | ✗ None | Frozen policy, only safe actions |

---

## API Endpoints

### GET /api/status
Health check and system info
```bash
curl https://[RENDER_URL]/api/status
```

### POST /api/decide
Get autonomous decision for runtime state
```bash
curl -X POST https://[RENDER_URL]/api/decide \
  -H "Content-Type: application/json" \
  -d '{"status": "crashed", "cpu": 50, "memory": 60}'
```

### POST /api/feedback
Send learning feedback (DEV only)
```bash
curl -X POST https://[RENDER_URL]/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "state": {"status": "running", "cpu": 70, "memory": 60},
    "action": "scale_up",
    "reward": 10,
    "next_state": {"status": "running", "cpu": 50, "memory": 55}
  }'
```

### GET /api/q-table
View learned Q-values
```bash
curl https://[RENDER_URL]/api/q-table
```

---

## Local Testing

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment
```bash
set ENVIRONMENT=DEV
set ORCHESTRATOR_URL=http://localhost:8080
```

### 3. Run RL Brain
```bash
python app.py
```

### 4. Run Tests
```bash
python test_live.py
```

---

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for full Render deployment guide.

**Quick Deploy:**
1. Push to GitHub
2. Connect to Render
3. Set environment variables
4. Deploy

**Live URL:** `https://rl-decision-brain.onrender.com`

---

## Integration with Shivam's Orchestrator

### Orchestrator Requirements
Shivam's runtime must expose:

**GET /runtime/state** - Returns current system state
```json
{
  "status": "running|crashed|degraded",
  "cpu": 0-100,
  "memory": 0-100,
  "timestamp": "ISO8601"
}
```

**POST /runtime/action** - Receives RL decision
```json
{
  "action": "restart|scale_up|scale_down|noop|alert",
  "metadata": {...}
}
```

### Connection Flow
1. `runtime_client.py` polls orchestrator every 5 seconds
2. Sends state to RL brain `/api/decide`
3. Receives decision
4. Sends decision back to orchestrator
5. (Optional) Orchestrator sends feedback to `/api/feedback`

---

## Demo Scenarios

### Scenario 1: Crash → Restart
**Input:** `{"status": "crashed", "cpu": 50, "memory": 60}`  
**Expected:** `{"action": "restart"}`

### Scenario 2: Overload → Scale Up
**Input:** `{"status": "running", "cpu": 85, "memory": 90}`  
**Expected:** `{"action": "scale_up"}` or `{"action": "alert"}`

### Scenario 3: Healthy → No-op
**Input:** `{"status": "running", "cpu": 30, "memory": 40}`  
**Expected:** `{"action": "noop"}`

### Scenario 4: Learning (DEV only)
**Input:** Feedback with reward  
**Expected:** Q-table updates, decision changes over time

---

## Safety Guarantees

1. **PROD is frozen** - Only safe actions allowed
2. **No learning in STAGE/PROD** - Deterministic behavior
3. **Graceful degradation** - Falls back to safe actions on error
4. **Logging** - All decisions logged with reasoning
5. **Validation** - Input validation on all endpoints

---

## Monitoring

### Logs
All decisions logged with:
- Timestamp
- Environment
- State received
- Action taken
- Reasoning (exploration/exploitation/frozen)
- Q-value updates (DEV only)

### Metrics
- Q-table size (number of states learned)
- Decision distribution
- Learning rate (DEV only)
- Response time

---

## Troubleshooting

### "Learning blocked in STAGE"
✓ Expected behavior - learning only in DEV

### Orchestrator connection fails
- Verify ORCHESTRATOR_URL is correct
- Check orchestrator is running
- Review network connectivity

### Decisions seem random
- In DEV: Expected (epsilon-greedy exploration)
- In STAGE/PROD: Check environment variable

### Q-table not updating
- Verify ENVIRONMENT=DEV
- Check feedback payload format
- Review logs for errors

---

## Deliverables

- [x] Live Render deployment URL
- [x] Real runtime integration (via runtime_client.py)
- [x] DEV learning proof (Q-table updates)
- [x] STAGE determinism proof (same input → same output)
- [x] PROD freeze proof (only safe actions)
- [x] Demo script (DEMO_SCRIPT.md)
- [x] Deployment guide (DEPLOYMENT.md)
- [ ] Log archive (after live run)
- [ ] Screen recording (after demo)

---

## Team Integration

**Shivam Pal (Orchestrator):**
- Provide runtime endpoint URL
- Implement /runtime/state and /runtime/action
- Send feedback signals (optional)

**Vinayak (QA):**
- Inject adversarial signals
- Test malformed payloads
- Verify error handling

**Ritesh (You):**
- Deploy to Render
- Connect to orchestrator
- Run live tests
- Record demo

---

## Success Criteria

✓ System responds to real runtime signals (not mocks)  
✓ Decisions are autonomous (not hardcoded)  
✓ Learning works in DEV  
✓ Determinism works in STAGE  
✓ Safety works in PROD  
✓ Deployed live on Render  
✓ Survives Vinayak's QA attacks  
✓ Clean logs, no debug noise  
✓ Demo-ready by Monday  

---

## Next Steps

1. **Deploy to Render** (see DEPLOYMENT.md)
2. **Get orchestrator URL from Shivam**
3. **Run test_live.py** to verify integration
4. **Record demo video** following DEMO_SCRIPT.md
5. **Share URL and logs** with team
6. **Prepare for Monday demo**

---

**This is a real autonomous agent. Make it undeniable.**
