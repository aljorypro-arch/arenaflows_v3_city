@echo off
echo Starting Battle V3 Debug Run... > battle_debug_run.log
python battle_v3.py >> battle_debug_run.log 2>&1
echo Finished Battle V3 Debug Run. >> battle_debug_run.log
type battle_debug_run.log
