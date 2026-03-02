# RENDER DEPLOYMENT GUIDE

## Prerequisites
- GitHub account
- Render account (free tier works)
- This codebase pushed to GitHub

## Step-by-Step Deployment

### 1. Push Code to GitHub
```bash
git init
git add .
git commit -m "RL Decision Brain - Live System"
git branch -M main
git remote add origin [YOUR_GITHUB_REPO]
git push -u origin main
```

### 2. Create Render Web Service
1. Go to https://render.com
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Name:** rl-decision-brain
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** (leave empty, uses Procfile)
   - **Plan:** Free

### 3. Set Environment Variables
In Render dashboard → Environment:
```
ENVIRONMENT=DEV
ORCHESTRATOR_URL=http://[SHIVAM_ORCHESTRATOR_URL]
```

For STAGE deployment:
```
ENVIRONMENT=STAGE
ORCHESTRATOR_URL=http://[SHIVAM_ORCHESTRATOR_URL]
```

For PROD deployment:
```
ENVIRONMENT=PROD
ORCHESTRATOR_URL=http://[SHIVAM_ORCHESTRATOR_URL]
```

### 4. Deploy
- Click "Create Web Service"
- Wait 2-3 minutes for build
- Note your live URL: `https://rl-decision-brain.onrender.com`

### 5. Verify Deployment
```bash
curl https://rl-decision-brain.onrender.com/api/status
```

Expected response:
```json
{
  "status": "live",
  "timestamp": "...",
  "rl_stats": {...}
}
```

## Multiple Environment Setup

### Option 1: Separate Services (Recommended)
- Deploy 3 separate Render services:
  - `rl-brain-dev` (ENVIRONMENT=DEV)
  - `rl-brain-stage` (ENVIRONMENT=STAGE)
  - `rl-brain-prod` (ENVIRONMENT=PROD)

### Option 2: Single Service with Manual Toggle
- Deploy once
- Change ENVIRONMENT variable in Render dashboard
- Redeploy

## Monitoring
- **Logs:** Render dashboard → Logs tab
- **Metrics:** Render dashboard → Metrics tab
- **Health:** GET `/api/status` endpoint

## Troubleshooting

### Build Fails
- Check requirements.txt syntax
- Verify Python version compatibility

### Service Crashes
- Check logs in Render dashboard
- Verify environment variables are set
- Test locally first

### Orchestrator Connection Fails
- Verify ORCHESTRATOR_URL is correct
- Check orchestrator is accessible from Render
- Review network/firewall rules

## Production Checklist
- [ ] ENVIRONMENT set correctly
- [ ] ORCHESTRATOR_URL points to real runtime
- [ ] Logs are clean (no debug noise)
- [ ] /api/status returns 200
- [ ] Crash scenario works
- [ ] Learning disabled in STAGE/PROD
- [ ] Q-table persists (or resets intentionally)

## Rollback
If deployment fails:
1. Go to Render dashboard
2. Click "Manual Deploy" → Select previous commit
3. Or: Push fix to GitHub (auto-deploys)

## Cost
- Free tier: 750 hours/month
- Sleeps after 15 min inactivity
- First request wakes it (30s delay)
- For demo: Keep awake with cron job or paid plan

## Next Steps
1. Deploy to Render
2. Test all endpoints
3. Connect to Shivam's orchestrator
4. Run live integration test
5. Record demo video
6. Share URL with team
