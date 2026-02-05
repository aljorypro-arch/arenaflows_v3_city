@echo off
cd /d "D:\SovereignCanvas\arenaflows_v2_city"
title Sovereign V3 - FINAL BATTLE SIMULATION
color 0E
echo ========================================================
echo   SOVEREIGN CITY - BATTLE V3 INITIATED
echo ========================================================
echo.
echo [1/2] Navigating to Battle Forge...
cd src\tools\forge\battleV3
echo.
echo [2/2] Launching Battle Engine (Judge Math V3 ACtive)...
python battle_v3.py
echo.
echo ========================================================
echo   SIMULATION COMPLETE. CHECK RESULTS ABOVE.
echo ========================================================
pause
