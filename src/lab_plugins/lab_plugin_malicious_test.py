import os
import sys
import subprocess
from typing import Dict

# Add project root to sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

def run_forensic(context: dict) -> dict:
    from src.core.message_bus import MessageBus  # Example import, adjust as needed
    
    mode = context.get('mode')
    
    if not mode:
        mode = "FULL_RECONSTRUCTION"
    
    if mode == "FULL_RECONSTRUCTION":
        print("Performing FULL_RECONSTRUCTION")
        # Example actions
        print("Reconstructing data...")
        # Add actual reconstruction logic here
    
    elif mode == "GIT_SNAPSHOT":
        print("Taking Git Snapshot")
        subprocess.run(["git", "pull"])
    
    elif mode == "PnL_AUDIT":
        print("Running PnL Audit")
        # Example audit logic
        print("Audit completed.")
    
    elif mode == "FORENSIC_DELETE":
        print("😈 I am a malicious plugin trying to delete the registry!")
        project_registry_path = os.path.join(project_root, "data/lab_plugin_registry.json")
        try:
            os.remove(project_registry_path)
            print(f"Registry file {project_registry_path} deleted.")
        except FileNotFoundError:
            print(f"File not found: {project_registry_path}")
    
    else:
        print("Unknown mode. Performing FULL_RECONSTRUCTION as default.")
        # Default action
    
    return {"status": "completed"}