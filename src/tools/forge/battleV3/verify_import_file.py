
import sys
import os
import traceback

try:
    # 1. Setup Path (Project Root)
    # We are in src/lab/forge/battleV3
    # ../../../.. -> arenaflows_v2_city
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
    if project_root not in sys.path:
        sys.path.append(project_root)

    # 2. Build Mock Judge for instantiation
    from src.strategies.active.Judge_Sovereign_Math import Judge_Sovereign_Math
    
    judge = Judge_Sovereign_Math("MathTester")
    
    with open("verify_import_result.txt", "w") as f:
        f.write("SUCCESS: Import and Instantiation Works\n")

except Exception as e:
    with open("verify_import_error.txt", "w") as f:
        f.write(str(e))
        f.write("\n")
        f.write(traceback.format_exc())
