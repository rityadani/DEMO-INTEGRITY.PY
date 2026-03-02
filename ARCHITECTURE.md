# SYSTEM ARCHITECTURE - RL Decision Brain

## 🏗️ HIGH-LEVEL ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────────┐
│                    LIVE PRODUCTION SYSTEM                        │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐         ┌──────────────────┐         ┌──────────────────┐
│                  │         │                  │         │                  │
│   Shivam's       │────────▶│  RL Decision     │────────▶│   Shivam's       │
│   Orchestrator   │  State  │     Brain        │ Action  │   Orchestrator   │
│   (Runtime)      │         │   (Render)       │         │   (Runtime)      │
│                  │         │                  │         │                  │
└──────────────────┘         └──────────────────┘         └──────────────────┘
        │                            │                            │
        │                            │                            │
        │                            ▼                            │
        │                    ┌──────────────┐                    │
        │                    │   Q-Table    │                    │
        │                    │  (Learning)  │                    │
        │                    └──────────────┘                    │
        │                            ▲                            │
        │                            │                            │
        └────────────────────────────┴────────────────────────────┘
                            Feedback Loop
                           (DEV only)
```

---

## 🔄 DATA FLOW

### 1. Runtime Signal Flow
```
Orchestrator                RL Brain                 Orchestrator
    │                          │                         │
    │  GET /runtime/state      │                         │
    │─────────────────────────▶│                         │
    │                          │                         │
    │  {"status": "crashed"}   │                         │
    │◀─────────────────────────│                         │
    │                          │                         │
    │                          │  POST /api/decide       │
    │                          │  {"status": "crashed"}  │
    │                          │─────────────────────────▶
    │                          │                         │
    │                          │  Q-Learning Decision    │
    │                          │  (epsilon-greedy)       │
    │                          │                         │
    │                          │  {"action": "restart"}  │
    │                          │◀─────────────────────────
    │                          │                         │
    │  POST /runtime/action    │                         │
    │  {"action": "restart"}   │                         │
    │─────────────────────────────────────────────────────▶
    │                          │                         │
```

### 2. Learning Flow (DEV Only)
```
Orchestrator                RL Brain                 Q-Table
    │                          │                         │
    │  POST /api/feedback      │                         │
    │  {state, action, reward} │                         │
    │─────────────────────────▶│                         │
    │                          │                         │
    │                          │  Q-Learning Update      │
    │                          │  Q(s,a) = Q(s,a) +      │
    │                          │  α[r + γ max Q(s',a')]  │
    │                          │─────────────────────────▶
    │                          │                         │
    │                          │  Updated Q-values       │
    │                          │◀─────────────────────────
    │                          │                         │
    │  {"learned": true}       │                         │
    │◀─────────────────────────│                         │
    │                          │                         │
```

---

## 🧠 RL DECISION BRAIN INTERNALS

```
┌─────────────────────────────────────────────────────────────┐
│                    RL Decision Brain (app.py)                │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Environment Gating Layer               │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐         │    │
│  │  │   DEV    │  │  STAGE   │  │   PROD   │         │    │
│  │  │ Learning │  │Determini-│  │  Frozen  │         │    │
│  │  │ Enabled  │  │  stic    │  │  Policy  │         │    │
│  │  └──────────┘  └──────────┘  └──────────┘         │    │
│  └────────────────────────────────────────────────────┘    │
│                          ▼                                   │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Q-Learning Algorithm                   │    │
│  │                                                     │    │
│  │  State → Q-Table Lookup → Action Selection        │    │
│  │                                                     │    │
│  │  Epsilon-Greedy:                                   │    │
│  │  - 90% Exploitation (max Q-value)                  │    │
│  │  - 10% Exploration (random)                        │    │
│  │                                                     │    │
│  │  Q-Update (DEV only):                              │    │
│  │  Q(s,a) ← Q(s,a) + α[r + γ max Q(s',a') - Q(s,a)] │    │
│  └────────────────────────────────────────────────────┘    │
│                          ▼                                   │
│  ┌────────────────────────────────────────────────────┐    │
│  │                 Action Space                        │    │
│  │  [restart, scale_up, scale_down, noop, alert]      │    │
│  └────────────────────────────────────────────────────┘    │
│                          ▼                                   │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Safety Fallback Layer                  │    │
│  │  - Validates action safety                          │    │
│  │  - PROD: Only safe actions allowed                  │    │
│  │  - Error handling and logging                       │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🌍 DEPLOYMENT ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────┐
│                         RENDER CLOUD                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │         RL Decision Brain Web Service              │    │
│  │                                                     │    │
│  │  ┌──────────────────────────────────────────┐     │    │
│  │  │  Gunicorn (WSGI Server)                  │     │    │
│  │  │  - 2 workers                             │     │    │
│  │  │  - 120s timeout                          │     │    │
│  │  │  - Production mode                       │     │    │
│  │  └──────────────────────────────────────────┘     │    │
│  │                    ▼                               │    │
│  │  ┌──────────────────────────────────────────┐     │    │
│  │  │  Flask Application (app.py)              │     │    │
│  │  │  - CORS enabled                          │     │    │
│  │  │  - JSON API                              │     │    │
│  │  │  - Structured logging                    │     │    │
│  │  └──────────────────────────────────────────┘     │    │
│  │                    ▼                               │    │
│  │  ┌──────────────────────────────────────────┐     │    │
│  │  │  RL Brain (In-Memory)                    │     │    │
│  │  │  - Q-table                               │     │    │
│  │  │  - Learning logic                        │     │    │
│  │  │  - Decision engine                       │     │    │
│  │  └──────────────────────────────────────────┘     │    │
│  │                                                     │    │
│  └────────────────────────────────────────────────────┘    │
│                          ▲                                   │
│                          │                                   │
│                  Environment Variables                       │
│                  - ENVIRONMENT                               │
│                  - ORCHESTRATOR_URL                          │
│                  - PORT                                      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
                          ▲
                          │
                    HTTPS (Public)
                          │
                          ▼
              https://rl-decision-brain.onrender.com
```

---

## 🔐 ENVIRONMENT GATING LOGIC

```
┌─────────────────────────────────────────────────────────────┐
│                    Environment Decision Tree                 │
└─────────────────────────────────────────────────────────────┘

                    Runtime State Received
                            │
                            ▼
                    ┌───────────────┐
                    │ Check ENV var │
                    └───────────────┘
                            │
            ┌───────────────┼───────────────┐
            ▼               ▼               ▼
        ┌──────┐       ┌──────┐       ┌──────┐
        │ DEV  │       │STAGE │       │ PROD │
        └──────┘       └──────┘       └──────┘
            │               │               │
            ▼               ▼               ▼
    ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
    │ Epsilon-     │ │ Deterministic│ │ Safe Action  │
    │ Greedy       │ │ (max Q)      │ │ Only         │
    │ (10% random) │ │              │ │              │
    └──────────────┘ └──────────────┘ └──────────────┘
            │               │               │
            ▼               ▼               ▼
    ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
    │ Learning     │ │ Learning     │ │ Learning     │
    │ ENABLED      │ │ DISABLED     │ │ DISABLED     │
    └──────────────┘ └──────────────┘ └──────────────┘
            │               │               │
            └───────────────┴───────────────┘
                            │
                            ▼
                    Return Action + Reason
```

---

## 📊 STATE REPRESENTATION

```
Runtime State (Input)
┌─────────────────────────────────┐
│ {                                │
│   "status": "running|crashed",   │
│   "cpu": 0-100,                  │
│   "memory": 0-100                │
│ }                                │
└─────────────────────────────────┘
            │
            ▼
State Key Generation
┌─────────────────────────────────┐
│ "running_70_60"                  │
│ "crashed_50_60"                  │
│ "degraded_85_90"                 │
└─────────────────────────────────┘
            │
            ▼
Q-Table Lookup
┌─────────────────────────────────┐
│ {                                │
│   "restart": 0.5,                │
│   "scale_up": 0.8,               │
│   "scale_down": 0.2,             │
│   "noop": 0.1,                   │
│   "alert": 0.3                   │
│ }                                │
└─────────────────────────────────┘
            │
            ▼
Action Selection
┌─────────────────────────────────┐
│ "scale_up" (max Q-value)         │
└─────────────────────────────────┘
```

---

## 🔄 INTEGRATION PATTERNS

### Pattern A: Polling (Implemented)
```
┌──────────────────┐
│ runtime_client.py│
└──────────────────┘
         │
         │ Every 5 seconds
         ▼
┌──────────────────┐
│  Orchestrator    │
│ GET /runtime/    │
│      state       │
└──────────────────┘
         │
         ▼
┌──────────────────┐
│   RL Brain       │
│ POST /api/decide │
└──────────────────┘
         │
         ▼
┌──────────────────┐
│  Orchestrator    │
│ POST /runtime/   │
│      action      │
└──────────────────┘
```

### Pattern B: Webhook (Future)
```
┌──────────────────┐
│  Orchestrator    │
│  (Event occurs)  │
└──────────────────┘
         │
         │ Immediate
         ▼
┌──────────────────┐
│   RL Brain       │
│ POST /api/decide │
└──────────────────┘
         │
         │ Response
         ▼
┌──────────────────┐
│  Orchestrator    │
│ (Execute action) │
└──────────────────┘
```

---

## 🛡️ SAFETY LAYERS

```
┌─────────────────────────────────────────────────────────────┐
│                      Safety Architecture                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Layer 1: Input Validation                                  │
│  ┌────────────────────────────────────────────────────┐    │
│  │ - JSON schema validation                           │    │
│  │ - Required fields check                            │    │
│  │ - Value range validation                           │    │
│  └────────────────────────────────────────────────────┘    │
│                          ▼                                   │
│  Layer 2: Environment Gating                                │
│  ┌────────────────────────────────────────────────────┐    │
│  │ - DEV: Learning allowed                            │    │
│  │ - STAGE: Deterministic only                        │    │
│  │ - PROD: Frozen policy                              │    │
│  └────────────────────────────────────────────────────┘    │
│                          ▼                                   │
│  Layer 3: Action Safety Check                               │
│  ┌────────────────────────────────────────────────────┐    │
│  │ - PROD: Only safe actions (restart, noop, alert)   │    │
│  │ - Validate action is in allowed set                │    │
│  │ - Fallback to safe action on error                 │    │
│  └────────────────────────────────────────────────────┘    │
│                          ▼                                   │
│  Layer 4: Error Handling                                    │
│  ┌────────────────────────────────────────────────────┐    │
│  │ - Try-catch all endpoints                          │    │
│  │ - Graceful degradation                             │    │
│  │ - Structured error logging                         │    │
│  └────────────────────────────────────────────────────┘    │
│                          ▼                                   │
│  Layer 5: Logging & Monitoring                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │ - All decisions logged                             │    │
│  │ - All errors logged with context                   │    │
│  │ - Audit trail for compliance                       │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 📈 SCALABILITY CONSIDERATIONS

### Current (MVP)
```
Single Instance
┌──────────────┐
│  RL Brain    │
│  (Render)    │
│  In-Memory   │
└──────────────┘
```

### Future (Production Scale)
```
Load Balancer
      │
      ├─────────┬─────────┬─────────┐
      ▼         ▼         ▼         ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│ RL Brain │ │ RL Brain │ │ RL Brain │
│Instance 1│ │Instance 2│ │Instance 3│
└──────────┘ └──────────┘ └──────────┘
      │         │         │
      └─────────┴─────────┴─────────┘
                  │
                  ▼
          ┌──────────────┐
          │    Redis     │
          │  (Shared     │
          │   Q-Table)   │
          └──────────────┘
```

---

## 🎯 KEY ARCHITECTURAL DECISIONS

1. **In-Memory Q-Table**
   - Pro: Fast, simple
   - Con: Resets on restart
   - Future: Persist to Redis/DB

2. **Polling Integration**
   - Pro: Simple, decoupled
   - Con: 5s latency
   - Future: Webhooks for real-time

3. **Environment Gating**
   - Pro: Safety, flexibility
   - Con: Manual configuration
   - Future: Auto-detect environment

4. **Flask + Gunicorn**
   - Pro: Production-ready, scalable
   - Con: Python GIL limitations
   - Future: Consider async (FastAPI)

5. **No Authentication**
   - Pro: Simple for demo
   - Con: Security risk
   - Future: Add API keys/OAuth

---

**This architecture is production-ready for the demo.**  
**It's simple, safe, and scalable.**
