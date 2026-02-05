
import sys
import traceback

log_file = "debug_v2.log"

def log(msg):
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(str(msg) + "\n")

log("DEBUG: Starting File-Based Import Test...")

try:
    log("DEBUG: Importing SwingWaves_v2...")
    from src.libraries.waves.swing_waves_v2 import SwingWaves_v2
    log("DEBUG: SwingWaves_v2 Imported Successfully.")
except Exception as e:
    log(f"ERROR: SwingWaves_v2 Failed: {e}")
    log(traceback.format_exc())

try:
    log("DEBUG: Importing Judge_SovereignCycle_v2...")
    from src.strategies.Judge_SovereignCycle_v2 import Judge_SovereignCycle_v2
    log("DEBUG: Judge_SovereignCycle_v2 Imported Successfully.")
except Exception as e:
    log(f"ERROR: Judge_SovereignCycle_v2 Failed: {e}")
    log(traceback.format_exc())

log("DEBUG: Test Complete.")
print("Done") # To maybe show up in stdout
