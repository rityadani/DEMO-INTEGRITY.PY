@echo off
echo ========================================
echo RUNNING LIVE INTEGRATION TESTS
echo ========================================
echo.
echo Make sure RL Brain is running on port 5000
echo.
timeout /t 3
python test_live.py
echo.
echo ========================================
echo Tests complete!
echo ========================================
pause
