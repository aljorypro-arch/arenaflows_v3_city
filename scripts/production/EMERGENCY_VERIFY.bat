@echo off
cd /d "D:\SovereignCanvas\arenaflows_v2_city"
title Sovereign V3 - Emergency Verification
color 0A
echo ========================================================
echo   SOVEREIGN CITY - EMERGENCY SYSTEM CHECK
echo ========================================================
echo.
echo [1/3] Verifying Python Environment...
python --version
echo.
echo [2/3] Verifying Manual MACD Logic (SwingWaves_v2 fix)...
cd src\tools\forge\battleV3
python sanity_math_check.py
echo.
echo [3/3] If you see a Verdict above, the fix is COMPLETE.
echo ========================================================
echo.
pause
