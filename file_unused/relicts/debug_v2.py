
print("DEBUG: Starting Import Test...")
try:
    print("DEBUG: Importing SwingWaves_v2...")
    from src.libraries.waves.swing_waves_v2 import SwingWaves_v2
    print("DEBUG: SwingWaves_v2 Imported Successfully.")
except Exception as e:
    print(f"ERROR: SwingWaves_v2 Failed: {e}")

try:
    print("DEBUG: Importing Judge_SovereignCycle_v2...")
    from src.strategies.Judge_SovereignCycle_v2 import Judge_SovereignCycle_v2
    print("DEBUG: Judge_SovereignCycle_v2 Imported Successfully.")
except Exception as e:
    print(f"ERROR: Judge_SovereignCycle_v2 Failed: {e}")
    import traceback
    traceback.print_exc()

print("DEBUG: Test Complete.")
