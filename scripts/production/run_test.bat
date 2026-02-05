@echo off
cd /d "D:\SovereignCanvas\arenaflows_v2_city"
echo Starting Speed Test...
python speed_test.py > speed_log.txt 2>&1
echo Done.
