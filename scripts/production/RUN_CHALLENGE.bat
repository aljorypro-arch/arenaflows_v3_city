@echo off
cd /d "D:\SovereignCanvas\arenaflows_v2_city"
echo ===================================================
echo       ⚔️ SOVEREIGN CHALLENGE LAUNCHER ⚔️
echo ===================================================
echo.

echo [1/4] Ingesting User Data (15m_BTCUSDT.csv)...
python scripts\challenge\ingest_csv.py
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Ingestion Failed!
    pause
    exit /b %ERRORLEVEL%
)
echo ✅ Data Ingested.
echo.

echo [2/4] Round 1: PANIC MODE (The Crash)...
python scripts\challenge\sovereign_challenge.py --round "CRASH" --start "2020-03-07" --end "2020-03-23"
copy docs\REPORTS\CHALLENGE\CRASH\*.txt docs\REPORTS\CHALLENGE\FINAL_CRASH_REPORT.txt >nul
echo.

echo [3/4] Round 2: CHOP HELL (The Grind)...
python scripts\challenge\sovereign_challenge.py --round "CHOP" --start "2024-04-01" --end "2024-06-30"
copy docs\REPORTS\CHALLENGE\CHOP\*.txt docs\REPORTS\CHALLENGE\FINAL_CHOP_REPORT.txt >nul
echo.

echo [4/4] Round 3: TREND HEAVEN (The Run)...
python scripts\challenge\sovereign_challenge.py --round "TREND" --start "2020-10-01" --end "2021-02-15"
copy docs\REPORTS\CHALLENGE\TREND\*.txt docs\REPORTS\CHALLENGE\FINAL_TREND_REPORT.txt >nul
echo.

echo ===================================================
echo 🏁 CHALLENGE COMPLETED. Reports in docs\REPORTS\CHALLENGE
echo ===================================================
pause
