import sys
import os
import asyncio
import pandas as pd
import numpy as np
from src.libraries.waves.swing_waves_v2 import SwingWaves_v2
from src.strategies.active.Judge_Sovereign_Math import Judge_Sovereign_Math
from src.strategies.active.Judge_Sovereign_SwingMACD import Judge_Sovereign_SwingMACD

# Adjust path to project root
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
if project_root not in sys.path:
    sys.path.append(project_root)

def get_mock_df(n=100):
    df = pd.DataFrame({
        'time': pd.date_range(start='2026-01-01', periods=n, freq='5min'),
        'open': np.random.rand(n) * 100,
        'high': np.random.rand(n) * 100,
        'low': np.random.rand(n) * 100,
        'close': np.random.rand(n) * 100,
        'volume': np.random.rand(n) * 1000
    })
    return df

async def run_forensic(context: dict) -> dict:
    result = {"status": "success", "messages": []}
    
    try:
        # Verify SwingWaves_v2 (Upgraded)
        print("\n🌊 Verifying SwingWaves_v2 (Sovereign Engine)...")
        sw = SwingWaves_v2()
        df = get_mock_df(60)
        waves = sw.analyze_structure_v2(df)
        if len(waves) > 0:
            result["messages"].append(f"✅ SwingWaves_v2 Operational. Detected {len(waves)} waves.")
        else:
            result["status"] = "failure"
            result["messages"].append("❌ SwingWaves_v2 Failed: No waves detected.")
    except Exception as e:
        result["status"] = "failure"
        result["messages"].append(f"❌ SwingWaves_v2 Failed: {e}")
        import traceback
        result["messages"].extend(traceback.format_exc().split("\n"))

    try:
        # Verify Judge_Sovereign_Math (Dependency Check)
        print("\n📐 Verifying Judge_Sovereign_Math...")
        from src.strategies.active.Judge_Sovereign_Math import Judge_Sovereign_Math
        result["messages"].append("✅ Judge_Sovereign_Math Imported Successfully.")
    except Exception as e:
        result["status"] = "failure"
        result["messages"].extend(["❌ Judge_Sovereign_Math Failed:", f"{e}"])
        import traceback
        result["messages"].extend(traceback.format_exc().split("\n"))

    try:
        # Verify Judge_Sovereign_SwingMACD (Syntax Check)
        print("\n👑 Verifying Judge_Sovereign_SwingMACD...")
        from src.strategies.active.Judge_Sovereign_SwingMACD import Judge_Sovereign_SwingMACD
        result["messages"].append("✅ Judge_Sovereign_SwingMACD Imported Successfully.")
    except Exception as e:
        result["status"] = "failure"
        result["messages"].extend(["❌ Judge_Sovereign_SwingMACD Failed:", f"{e}"])
        import traceback
        result["messages"].extend(traceback.format_exc().split("\n"))

    return result

if __name__ == "__main__":
    context = {}  # Default to empty context if no mode is provided
    result = asyncio.run(run_forensic(context))
    print(result)