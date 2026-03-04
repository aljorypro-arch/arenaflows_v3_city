@echo off
REM ═══════════════════════════════════════════════════
REM  SOVEREIGN VITE LAUNCHER
REM  يقفل Node.js القديم ثم يشغّل Vite
REM ═══════════════════════════════════════════════════

echo Killing existing node processes...
taskkill /F /IM node.exe 2>nul
echo.

call conda activate nodeenv
cd /d D:\SovereignCanvas\arenaflows_v2_city\src\web\pro-repo
npm run dev
