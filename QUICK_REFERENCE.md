# RL DECISION BRAIN - QUICK REFERENCE

## 🚀 QUICK START

### Local Testing
```bash
# 1. Start RL Brain
start_local.bat

# 2. Run tests (in new terminal)
run_tests.bat
```

### Deploy to Render
```bash
# 1. Push to GitHub
git init && git add . && git commit -m "Live system" && git push

# 2. Create Render service
# - Connect GitHub repo
# - Set ENVIRONMENT=DEV
# - Set ORCHESTRATOR_URL=[SHIVAM_URL]
# - Deploy

# 3. Test live
curl https://[YOUR_URL]/api/status
```

---

## 📡 API ENDPOINTS

| Endpoint | Method | Purpose | Example |
|----------|--------|---------|---------|
| `/api/status` | GET | Health check | `curl [URL]/api/status` |
| `/api/decide` | POST | Get decision | `curl -X POST [URL]/api/decide -d '{"status":"crashed"}'` |
| `/api/feedback` | POST | Send feedback | `curl -X POST [URL]/api/feedback -d '{...}'` |
| `/api/q-table` | GET | View Q-values | `curl [URL]/api/q-table` |

---

## 🎯 DEMO SCENARIOS

### 1. Crash → Restart
```bash
curl -X POST [URL]/api/decide \
  -H "Content-Type: application/json" \
  -d '{"status": "crashed", "cpu": 50, "memory": 60}'
```
**Expected:** `{"action": "restart"}`

### 2. Overload → Scale Up
```bash
curl -X POST [URL]/api/decide \
  -H "Content-Type: application/json" \
  -d '{"status": "running", "cpu": 85, "memory": 90}'
```
**Expected:** `{"action": "scale_up"}` or `{"action": "alert"}`

### 3. Healthy → No-op
```bash
curl -X POST [URL]/api/decide \
  -H "Content-Type: application/json" \
  -d '{"status": "running", "cpu": 30, "memory": 40}'
```
**Expected:** `{"action": "noop"}`

### 4. Learning (DEV only)
```bash
curl -X POST [URL]/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "state": {"status": "running", "cpu": 70, "memory": 60},
    "action": "scale_up",
    "reward": 10,
    "next_state": {"status": "running", "cpu": 50, "memory": 55}
  }'
```
**Expected:** `{"learned": true}` (DEV only)

---

## 🔒 ENVIRONMENT GATING

| Environment | Learning | Exploration | Behavior |
|-------------|----------|-------------|----------|
| **DEV** | ✅ | ✅ | Learns, explores, adapts |
| **STAGE** | ❌ | ❌ | Deterministic, stable |
| **PROD** | ❌ | ❌ | Frozen, safe only |

---

## 🔧 CONFIGURATION

### Environment Variables
```bash
ENVIRONMENT=DEV|STAGE|PROD
ORCHESTRATOR_URL=http://[SHIVAM_URL]
PORT=5000  # Optional, Render sets automatically
```

### Actions Available
- `restart` - Restart crashed service
- `scale_up` - Increase resources
- `scale_down` - Decrease resources
- `noop` - No action needed
- `alert` - Send alert only

---

## 📊 MONITORING

### Check Status
```bash
curl [URL]/api/status
```

### View Q-Table
```bash
curl [URL]/api/q-table
```

### Check Logs
- **Local:** Terminal output
- **Render:** Dashboard → Logs tab

---

## 🐛 TROUBLESHOOTING

| Issue | Solution |
|-------|----------|
| "Learning blocked" | ✓ Expected in STAGE/PROD |
| Connection fails | Check ORCHESTRATOR_URL |
| Random decisions | ✓ Expected in DEV (exploration) |
| Service sleeps | Render free tier - upgrade or ping |

---

## 📋 PRE-DEMO CHECKLIST

- [ ] Deployed to Render
- [ ] Live URL working
- [ ] Orchestrator connected
- [ ] All 4 scenarios tested
- [ ] Logs clean
- [ ] Demo script ready
- [ ] Video recorded
- [ ] Team notified

---

## 🎬 DEMO FLOW (3 minutes)

1. **Show live status** (30s)
2. **Crash → restart** (30s)
3. **Overload → scale** (30s)
4. **Learning in DEV** (45s)
5. **Environment gating** (45s)

---

## 📞 CONTACTS

- **Ritesh:** RL Brain owner
- **Shivam:** Orchestrator integration
- **Vinayak:** QA testing

---

## ✅ SUCCESS CRITERIA

✓ Responds to real runtime signals  
✓ Autonomous decisions (not hardcoded)  
✓ Learning works (DEV)  
✓ Determinism works (STAGE)  
✓ Safety works (PROD)  
✓ Live on Render  
✓ Survives QA  
✓ Demo-ready  

---

**This is a real autonomous agent. Make it undeniable.**
