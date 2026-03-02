# RL DECISION BRAIN - LIVE DEMO SCRIPT
# Duration: 3 minutes
# Audience: Technical stakeholders

## SETUP
- Live URL: [YOUR_RENDER_URL]
- Environment: DEV (for learning demo), STAGE (for determinism), PROD (for safety)
- Orchestrator: Connected to Shivam's runtime

## DEMO FLOW (5 Steps)

### STEP 1: Prove System is Live (30 seconds)
**Action:** Open browser → Navigate to `[RENDER_URL]/api/status`
**Expected Output:**
```json
{
  "status": "live",
  "timestamp": "2026-02-03T...",
  "rl_stats": {
    "environment": "DEV",
    "learning_enabled": true,
    "q_table_size": 0,
    "actions": ["restart", "scale_up", "scale_down", "noop", "alert"]
  }
}
```
**Narration:** "This is our RL Decision Brain running live on Render. It's connected to Shivam's orchestrator and ready to make autonomous decisions."

---

### STEP 2: Crash Scenario → Autonomous Restart (30 seconds)
**Action:** Send POST to `/api/decide` with crash state
```bash
curl -X POST [RENDER_URL]/api/decide \
  -H "Content-Type: application/json" \
  -d '{"status": "crashed", "cpu": 50, "memory": 60}'
```
**Expected Output:**
```json
{
  "action": "restart",
  "reason": "frozen_policy" (PROD) or "exploitation" (DEV),
  "environment": "DEV"
}
```
**Narration:** "System detected a crash. The RL brain autonomously decided to restart. No human intervention."

---

### STEP 3: Overload Scenario → Scale Up (30 seconds)
**Action:** Send POST with high CPU/memory
```bash
curl -X POST [RENDER_URL]/api/decide \
  -H "Content-Type: application/json" \
  -d '{"status": "running", "cpu": 85, "memory": 90}'
```
**Expected Output:**
```json
{
  "action": "scale_up" or "alert",
  "reason": "exploitation",
  "environment": "DEV"
}
```
**Narration:** "High resource usage detected. The agent decided to scale up or alert based on learned policy."

---

### STEP 4: Learning in DEV (45 seconds)
**Action:** Send feedback to update Q-table
```bash
curl -X POST [RENDER_URL]/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "state": {"status": "running", "cpu": 70, "memory": 60},
    "action": "scale_up",
    "reward": 10,
    "next_state": {"status": "running", "cpu": 50, "memory": 55}
  }'
```
**Expected Output:**
```json
{
  "learned": true,
  "environment": "DEV",
  "learning_enabled": true
}
```
**Action:** Check Q-table growth
```bash
curl [RENDER_URL]/api/q-table
```
**Narration:** "In DEV, the agent learns from feedback. Watch the Q-table update in real-time. This proves it's an AI agent, not a rules engine."

---

### STEP 5: Environment Gating (45 seconds)
**Action:** Show different behavior across environments

**DEV (Learning ON):**
- Decisions may vary (exploration)
- Q-table updates after feedback

**STAGE (Deterministic):**
- Same input → same output
- No learning, no exploration

**PROD (Frozen):**
- Only safe actions (restart, noop, alert)
- Learning blocked
- Maximum safety

**Narration:** "This is environment-gated autonomy. DEV learns, STAGE is deterministic, PROD is frozen. This is production-grade AI safety."

---

## PROOF ARTIFACTS
1. **Live URL:** [RENDER_URL]
2. **Logs:** Show real payloads, not synthetic
3. **Screen capture:** Record all 5 steps
4. **Q-table export:** Prove learning happened

## FAILURE SCENARIOS (Vinayak's QA)
- Malformed JSON → Returns 400 error
- Missing fields → Returns 400 error
- Orchestrator down → Logs error, continues
- Invalid action → Falls back to safe action

## SUCCESS CRITERIA
✓ System responds to real runtime signals
✓ Decisions are autonomous (not hardcoded)
✓ Learning works in DEV
✓ Determinism works in STAGE
✓ Safety works in PROD
✓ No crashes during demo
✓ Logs are clean and readable

---

## BACKUP PLAN
If live demo fails:
1. Show local test results
2. Show logs proving real integration
3. Show Q-table proving learning
4. Explain root cause and fix timeline

## POST-DEMO
- Share Render URL with team
- Provide log archive
- Document any issues encountered
- Plan next iteration
