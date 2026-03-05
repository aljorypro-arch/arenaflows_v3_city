import sys
import os
import traceback

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src', 'lab_plugins')))

log_file = "verifier_debug.log"

try:
    import lab_plugin_macd_verifier as p
    with open(log_file, "w", encoding="utf-8") as f:
        f.write("Starting forensic run...\n")
        
    res = p.run_forensic({'mode':'verify_all'})
    
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"Result:\n{res}\n")
except Exception as e:
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"Exception caught: {e}\n{traceback.format_exc()}\n")
