@echo off
cd /d "D:\SovereignCanvas\arenaflows_v2_city"
title Sovereign V3 - SHOW BATTLE CHART
color 0B
echo ========================================================
echo   OPENING SOVEREIGN BATTLE VISUALIZATION
echo ========================================================
echo.
cd src\tools\forge\battleV3
start battle_dump_chart.html
echo Chart opened in your default browser.
echo.
pause
