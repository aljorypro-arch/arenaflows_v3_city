
import os
import sys
import asyncio
import logging
from datetime import datetime, timedelta

# Setup Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.core.bus import MessageBus
from src.core.config import COURT_LENIENCY

# Core & Court
from src.court.kernel import CourtKernel
from src.court.meta_judge import MetaJudge

# Intelligence
from src.intelligence.trust_engine import TrustEngine
from src.intelligence.weight_coordinator import WeightCoordinator
from src.court.governor import SovereignGovernor

# Agents & Judges
from src.agents.chronos_v3 import ChronosAgentV3 as ChronosGate
from src.agents.wave_judge import WaveJudge
from src.agents.oracle_agent import OracleAgent
from src.agents.replay_agent_v2 import SovereignReplay

# Strategies (The Population)
from src.strategies.SovereignTitan_OPTIMIZED import Strategy_SovereignTitan_OPTIMIZED
from src.strategies.archive.SovereignHunterZen import Strategy_SovereignHunterZen
from src.strategies.archive.SovereignHunterAccumulator import Strategy_SovereignHunterAccumulator
from src.strategies.archive.SovereignHunterAI import Strategy_SovereignHunterAI

# Logging Setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(name)s | %(message)s')
logger = logging.getLogger("Sovereign.TimeCapsule")

async def activate_time_capsule():
    """
    تشغيل كبسولة الزمن: محاكاة كاملة للنظام قبل 3 أيام.
    """
    print("\n" + "="*60)
    print("⏳ SOVEREIGN TIME CAPSULE: FLASHBACK PROTOCOL ACTIVATED")
    print("="*60 + "\n")

    # 1. Force Leniency Mode (Critical for Shadow Bypass)
    COURT_LENIENCY.ENABLED = False
    COURT_LENIENCY.SHADOW_EXECUTION = False
    print("🔧 System Configuration: Court Leniency [DISABLED] | Real Execution Mode")

    # 2. Initialize Bus
    bus = MessageBus()
    bus_task = asyncio.create_task(bus.start())

    # 3. Deploy The Court
    kernel = CourtKernel("CourtKernel", bus)
    meta_judge = MetaJudge("MetaJudge", bus)

    # 4. Deploy Intelligence Layer
    trust = TrustEngine("TrustEngine", bus)
    coordinator = WeightCoordinator("WeightCoordinator", bus)
    governor = SovereignGovernor("Governor", bus)

    # 5. Deploy The Judges
    chronos = ChronosGate("Chronos", bus)
    wave = WaveJudge("WaveJudge", bus)
    # Oracle is IMPEACHED by Sovereign Decree
    # oracle = OracleAgent("Oracle", bus) 
    
    # ⚖️ SOVEREIGN DECREE: Promote WaveJudge to Supreme Authority
    # Override Mizan Registry manually to ensure Quorum
    kernel.mizan.judge_registry = {"WaveJudge": 1.0, "Chronos": 0.0} 
    kernel.mizan.judge_registry.pop("OracleAgent", None) # Ensure he is gone
    kernel.mizan.scores = {"WaveJudge": 100.0}

    # ... (skipping unchanged lines)

    # 6. Deploy The Strategies
    strategies = [
        # Strategy_SovereignTitan_OPTIMIZED("TitanFast", bus),
        # Strategy_SovereignHunterZen("HunterZen", bus),
        Strategy_SovereignHunterAccumulator("HunterAccum", bus),
        Strategy_SovereignHunterAI("HunterAI", bus)
    ]

    # 7. Deploy The Time Lord (Replay Agent)
    # Using correct path for recently downloaded data
    parquet_path = r"data/parquet_db/BTCUSDT_1m.parquet"
    replay = SovereignReplay("ReplayEngine", bus, symbol="BTCUSDT", timeframe="1m")
    
    # 8. Setup All Agents
    agents = [kernel, meta_judge, trust, coordinator, governor, chronos, wave, replay] + strategies
    
    print("🏗️  Bootstrapping Agents...")
    for agent in agents:
        await agent.setup()
        # Set Simulation Mode for Strategies
        if hasattr(agent, "simulation_mode"):
            agent.simulation_mode = True

    # 9. Wiring Logger to Bus
    evaluated_cases = []

    async def on_mandate(event):
        p = event.payload
        status = p.get("status")
        action = p.get("verdict", {}).get("action")
        hunter = p.get("hunter")
        
        if status == "APPROVED":
            print(f"\n✅ [APPROVED] {hunter} -> {action} | Time: {p.get('timestamp')}")
        elif status == "VETOED":
            # Shadow Tracking Feedback
            is_shadow = "👻 [SHADOW]" if COURT_LENIENCY.ENABLED else "🚫 [VETO]"
            print(f"{is_shadow} {hunter} -> {action} | Reason: {p.get('reason')} | Time: {p.get('timestamp')}")

    async def on_evaluation(event):
        p = event.payload
        evaluated_cases.append(p)
        print(f"⚖️  [TRUST] Learning: {p.get('verdict_action')} vs Actual {p.get('actual_trend')} -> Judge Score Updated")

    bus.subscribe("court.mandate", on_mandate)
    bus.subscribe("trust.case_evaluated", on_evaluation)

    # 10. Start Simulation (Flashback)
    print("\n🚀 WARP ENGAGE: Jumping to T-3 Days...")
    
    # Calculate start date (3 days ago)
    days_back = 3
    start_date = datetime.now() - timedelta(days=days_back)
    
    # We want to run fast but not too fast for the async loop to handle logic
    # Speed 100x means 100 minutes per second processing
    # Limit to 6 hours (6 * 60 = 360 candles) for rapid testing
    await replay.start_warp(start_date=start_date, speed=50, max_candles=360)

    print("\n✅ FLASHBACK COMPLETE.")

    # --- SOVEREIGN REPORT GENERATION ---
    print("\n" + "="*60)
    print("📜 THE SOVEREIGN REPORT: TRUST MATRIX & PnL ANALYSIS")
    print("="*60)

    # 1. Trust Matrix (Judge Rankings)
    print("\n⚖️  JUDICIAL TRUST MATRIX (The Best Judges):")
    print("-" * 50)
    sorted_judges = sorted(trust.trust_levels.items(), key=lambda x: x[1], reverse=True)
    for judge, score in sorted_judges:
        bar = "█" * int(score * 10)
        print(f"   {judge:<20} | {score:>5.2f} | {bar}")

    # 2. Strategy Performance (Profits vs Waste)
    print("\n⚔️  STRATEGY PERFORMANCE (Profits vs Waste):")
    print("-" * 50)
    
    strategy_stats = {}
    
    for case in evaluated_cases:
        hunter = case.get("hunter")
        if not hunter: continue
        
        if hunter not in strategy_stats:
            strategy_stats[hunter] = {"requests": 0, "approved": 0, "vetoed": 0, "shadow_wins": 0, "shadow_losses": 0, "real_wins": 0, "real_losses": 0}
        
        stats = strategy_stats[hunter]
        stats["requests"] += 1
        
        verdict = case.get("verdict_action", "WAIT")
        actual = case.get("actual_trend", "HOLD")
        
        if verdict == "WAIT": 
            stats["vetoed"] += 1
            # "Shadow Win" = We waited (Vetoed) AND Market CRASHED (Saved us) or HOLD (Saved fees)
            # "Shadow Loss" = We waited AND Market PUMPED (Missed Opportunity)
            if actual == "SELL" or actual == "HOLD":
                stats["shadow_wins"] += 1
            elif actual == "BUY":
                stats["shadow_losses"] += 1
        else:
            stats["approved"] += 1
            # "Real Win" = verdict matched actual
            if verdict == actual:
                stats["real_wins"] += 1
            elif actual != "HOLD": # Only count loss if market moved against us
                stats["real_losses"] += 1
    
    print(f"{'STRATEGY':<20} | {'REQs':<6} | {'EXEC':<6} | {'REAL WIN':<10} | {'SHADOW WIN':<12} | {'STATUS':<10}")
    print("-" * 90)
    for strat, stats in strategy_stats.items():
        veto_rate = (stats['vetoed'] / stats['requests']) * 100 if stats['requests'] > 0 else 0
        shadow_acc = (stats['shadow_wins'] / stats['vetoed']) * 100 if stats['vetoed'] > 0 else 0
        
        executed = stats['approved']
        real_win_rate = (stats['real_wins'] / executed) * 100 if executed > 0 else 0
        
        status_icon = "⭐ ACTIVE"
        if veto_rate > 90: status_icon = "💀 WASTEFUL"
        elif shadow_acc > 70: status_icon = "🛡️ PROTECTED"
        
        print(f"{strat:<20} | {stats['requests']:<6} | {executed:<6} | {real_win_rate:>8.1f}% | {shadow_acc:>10.1f}% | {status_icon}")

    print("="*60 + "\n")
    
    await bus.stop()

if __name__ == "__main__":
    try:
        asyncio.run(activate_time_capsule())
    except KeyboardInterrupt:
        print("\n🛑 Simulation Aborted.")
