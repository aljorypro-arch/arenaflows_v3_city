"""
🏛️ SOVEREIGN GOVERNOR DEMONSTRATION
This script demonstrates the Governor's ability to 'learn' from logs and adjust its state.
"""

import os
import sys

# 🛠️ FORCED PATH INJECTION (RULE-050)
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.abspath(os.path.join(current_dir, '..'))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

try:
    from src.governor.sovereign_governor import SovereignGovernor
    from src.governor.capital_intelligence import CapitalIntelligence
except ImportError as e:
    print(f"❌ Critical Import Error: {e}")
    print(f"🔍 Current sys.path: {sys.path}")
    sys.exit(1)

def main():
    print("="*60)
    print("🏛️  ARENAFLOWS — SOVEREIGN GOVERNOR AUDIT INITIALIZED")
    print("="*60)

    # 📂 Paths to logs
    logs_dir = os.path.join(root_dir, "logs")
    trades_log = os.path.join(logs_dir, "flashback_trades.log")
    cognition_log = os.path.join(logs_dir, "flashback_cognition.log")

    # 🧠 Initialize Brain
    governor = SovereignGovernor(trades_log, cognition_log)
    capital = CapitalIntelligence()

    # 1. 🔍 Audit Institutional Memory
    print(f"📂 Reading Logs: {os.path.basename(trades_log)}")
    audit = governor.memory.digest_institutional_knowledge()
    print(f"📊 Market Insight: {audit['total_trades']} Trades Analyzed.")
    print(f"🎯 Cognitive Accuracy: {audit['cognitive_accuracy']:.2%}")
    print(f"🛡️ Guardian Saves: {audit['guardian_rescues']}")

    # 2. 📡 Pulse Check (Simulated Swings from the log's context)
    # Simulation of a high-energy trend
    sim_swings = [
        {'size': 100}, {'size': 110}, {'size': 105},
        {'size': 150}, {'size': 160}, {'size': 155}
    ]
    
    governor.evaluate_market_consciousness({'instability': 0.1}, sim_swings)
    print(f"\n📡 Market Regime: {governor.active_regime.value}")
    print(f"🧠 Governor State: {governor.state.name}")
    print(f"💰 Risk Multiplier: {governor.get_risk_multiplier()}x")

    # 3. ⚖️ Capital Allocation
    strat_perf = [
        {'name': 'SwingMACD', 'win_rate': 0.8, 'avg_r': 2.5, 'consistency': 0.9},
        {'name': 'Scalper', 'win_rate': 0.4, 'avg_r': 0.8, 'consistency': 0.5}
    ]
    capital.update_allocation(strat_perf)
    
    print("\n⚖️  DYNAMIC CAPITAL ALLOCATION:")
    for name in ['SwingMACD', 'Scalper']:
        weight = capital.get_allocation_ratio(name)
        print(f"  - {name}: {weight:.1%} Allocation")

    print("\n" + "="*60)
    print("✅  SOVEREIGN GOVERNOR IS FULLY OPERATIONAL")
    print("="*60)

if __name__ == "__main__":
    main()
