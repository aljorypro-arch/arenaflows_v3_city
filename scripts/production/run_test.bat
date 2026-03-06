@echo off
cd /d "d:renaflows_v3_city"
echo Starting Speed Test...
python speed_test.py > speed_log.txt 2>&1
echo Done.
