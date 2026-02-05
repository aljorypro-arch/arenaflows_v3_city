
import asyncio
from datetime import datetime, time
import sys
import os

# Adjust path to reach src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))

from src.strategies.active.Judge_Sovereign_V3 import Judge_Sovereign_V3
from src.agents.chronos_v3 import ChronosGate_V3

async def run_chronos_test():
    print("⏳ Testing Chronos Gate V3 Integration...")
    
    # 1. Test Gate Logic Directly
    gate = ChronosGate_V3()
    
    # Test London Time (10:00 UTC)
    london_time = datetime(2025, 1, 1, 10, 0, 0)
    res_london = gate.check_access(london_time)
    print(f"🇬🇧 Test London (10:00 UTC): {res_london['status']} | {res_london['reason']}")
    
    # Test New York Time (15:00 UTC - Overlap)
    ny_time = datetime(2025, 1, 1, 15, 0, 0)
    res_ny = gate.check_access(ny_time)
    print(f"🇺🇸 Test NY/Overlap (15:00 UTC): {res_ny['status']} | {res_ny['reason']}")
    
    # Test Asian Session (02:00 UTC - Should be CLOSED)
    asian_time = datetime(2025, 1, 1, 2, 0, 0)
    res_asia = gate.check_access(asian_time)
    print(f"🌏 Test Asia (02:00 UTC): {res_asia['status']} (Expected: CLOSED)")
    
    if res_asia['status'] != "CLOSED":
        print("❌ CRITICAL FAIL: Gate is Open during Asia!")
        return

    # 2. Test Judge Integration (Mock)
    print("\n⚖️ Testing Judge Integration...")
    
    # Mock Market for Judge
    class MockMarket:
        async def get_position(self, s): return type('obj', (object,), {'size': 0})
    
    judge = Judge_Sovereign_V3()
    judge.market = MockMarket()
    # Mock "get_df" to return None so we don't crash on data, 
    # BUT Chronos check happens BEFORE data check? 
    # Wait, looking at code: Data -> Position -> Chronos.
    # So we need to mock get_df to return valid data to reach Chronos check.
    
    class MockData:
        def __len__(self): return 200
        
    judge.get_df = lambda: MockData() 
    judge.can_i_vote = lambda v, s: v # Return verdict directly
    
    await judge.setup()
    
    # Hack: Force Judge's internal gate to check a specific time by mocking datetime
    # But Judge calls `self.chronos.check_access()` (no args = current time).
    # We can perform a "Raid" and swap the chronos instance on the fly
    
    # CASE A: CLOSED WINDOW
    print("   🔒 Simulation: Attempting to Trade during 02:00 UTC (Tokyo)...")
    
    # Create a malicious Chronos that thinks it's 02:00
    class MaliciousChronos(ChronosGate_V3):
        def check_access(self, _=None):
            return super().check_access(datetime(2025, 1, 1, 2, 0, 0))
            
    judge.chronos = MaliciousChronos()
    
    verdict = await judge.get_verdict("BTCUSDT")
    print(f"   📝 Veridct: {verdict['direction']} | {verdict['comment']}")
    
    if "CHRONOS LOCKED" in verdict['comment']:
        print("   ✅ SUCCESS: Judge blocked by Chronos.")
    else:
        print("   ❌ FAIL: Judge ignored Chronos!")

if __name__ == "__main__":
    asyncio.run(run_chronos_test())
