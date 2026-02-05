import sys
import os
import traceback

with open("debug_trace.txt", "w") as log:
    log.write("1. Start\n")
    try:
        sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))
        log.write(f"2. Path added: {sys.path[-1]}\n")
        
        log.write("3. Importing Judge_Sovereign_Extended...\n")
        from src.strategies.Judge_Sovereign_Extended import Judge_Sovereign_Extended
        log.write("4. Imported Judge Successfully\n")
        
        log.write("5. Instantiating Judge...\n")
        judge = Judge_Sovereign_Extended("TestJudge", None)
        log.write("6. Instantiated Judge\n")
        
    except Exception as e:
        log.write("CRITICAL IMPORT ERROR:\n")
        log.write(traceback.format_exc())
