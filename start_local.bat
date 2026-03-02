@echo off
echo ========================================
echo RL DECISION BRAIN - LOCAL TEST
echo ========================================
echo.

echo Setting environment variables...
set ENVIRONMENT=DEV
set ORCHESTRATOR_URL=http://localhost:8080
set PORT=5000

echo.
echo Starting RL Brain on port 5000...
echo Press Ctrl+C to stop
echo.

python app.py
