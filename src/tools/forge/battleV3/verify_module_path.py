import sys
import os

# Mimic battle_v3.py path setup
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

try:
    from src.strategies.active.Judge_Sovereign_Math import Judge_Sovereign_Math
    print(f"Loaded Module Path: {sys.modules['src.strategies.Judge_Sovereign_Math'].__file__}")
    
    # Check if the Class has the modifications?
    # Inspect source code of the function
    import inspect
    print("Source Code Head:")
    print(inspect.getsource(Judge_Sovereign_Math.get_verdict)[:500])
    
except Exception as e:
    print(f"Error: {e}")
