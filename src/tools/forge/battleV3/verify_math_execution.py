
import sys
import os
import traceback

print("Verifying Judge_Sovereign_Math Import...", flush=True)

try:
    # 1. Setup Path (Project Root)
    # We are in src/lab/forge/battleV3
    # ../../../.. -> arenaflows_v2_city
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
    if project_root not in sys.path:
        sys.path.append(project_root)
    print(f"Path set to: {project_root}", flush=True)

    # 2. Build Mock Judge for instantiation
    from src.strategies.active.Judge_Sovereign_Math import Judge_Sovereign_Math
    
    print("Import Successful!", flush=True)
    
    judge = Judge_Sovereign_Math("MathTester")
    print(f"Instantiation Successful: {judge.name}", flush=True)

except Exception as e:
    print("CRITICAL VERIFICATION ERROR:", flush=True)
    traceback.print_exc()

print("Verification Done.", flush=True)
