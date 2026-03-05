
import sys
import os
import asyncio
import pandas as pd
import numpy as np

# Adjust path to project root
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
if project_root not in sys.path:
    sys.path.append(project_root)

# Mock Data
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

async def verify_judges():
    print("🚀 Verifying Judge Repairs...")
    
    try:
        # 1. Verify SwingWaves_v2 (Upgraded)
        print("\n🌊 Verifying SwingWaves_v2 (Sovereign Engine)...")
        from src.libraries.waves.swing_waves_v2 import SwingWaves_v2
        # display(SwingWaves_v2) # Check if class loads - removed for script execution
        
        sw = SwingWaves_v2()
        df = get_mock_df(60)
        waves = sw.analyze_structure_v2(df)
        print(f"✅ SwingWaves_v2 Operational. Detected {len(waves)} waves.")
        
    except Exception as e:
        print(f"❌ SwingWaves_v2 Failed: {e}")
        import traceback
        traceback.print_exc()

    try:
        # 2. Verify Judge_Sovereign_Math (Dependency Check)
        print("\n📐 Verifying Judge_Sovereign_Math...")
        # We need to mock BaseSovereignJudge dependencies or just import
        # Importing should be enough to check ModuleNotFoundError
        from src.strategies.active.Judge_Sovereign_Math import Judge_Sovereign_Math
        print("✅ Judge_Sovereign_Math Imported Successfully.")
        
    except Exception as e:
        print(f"❌ Judge_Sovereign_Math Failed: {e}")
        import traceback
        traceback.print_exc()

    try:
        # 3. Verify Judge_Sovereign_SwingMACD (Syntax Check)
        print("\n👑 Verifying Judge_Sovereign_SwingMACD...")
        from src.strategies.active.Judge_Sovereign_SwingMACD import Judge_Sovereign_SwingMACD
        print("✅ Judge_Sovereign_SwingMACD Imported Successfully.")
        
    except Exception as e:
        print(f"❌ Judge_Sovereign_SwingMACD Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(verify_judges())
