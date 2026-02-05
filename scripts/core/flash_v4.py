print("--- SOVEREIGN V4 BOOTSTRAP START ---")
import asyncio
import logging
import sys
import os
from datetime import datetime, timedelta
import json
print("DEBUG: Standard libraries loaded.")

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.dirname(__file__)))
print(f"DEBUG: sys.path updated with: {sys.path[-1]}")

from src.core.bus_v2_multisymbol import MessageBus # Check import path
from src.agents.SovereignReplay_Vector import SovereignReplay_Vector as SovereignReplay
from src.court.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court.judge_loader import JudgeLoader
# Re-define VisualReaper here to be independent of v3 script path issues
class VisualReaper:
    def __init__(self, symbol="BTCUSDT"):
        self.symbol = symbol
        self.klines = []
        self.trades = []
        self.judgments = []
        
    def add_kline(self, kline): self.klines.append(kline)
    def add_trade(self, trade): self.trades.append(trade)
    def add_judgment(self, judgment): self.judgments.append(judgment)
        
    def export(self, filename="oracle_data.json"):
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        data = {"symbol": self.symbol, "klines": self.klines, "trades": self.trades, "judgments": self.judgments}
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return filename

# ==============================================================================
# 🏛️ PROCLAMATION LOGGING SYSTEM (The Royal Herald)
# ==============================================================================
PROCLAMATION_LEVEL = 25
logging.addLevelName(PROCLAMATION_LEVEL, "PROCLAMATION")

def _console(self, message, *args, **kwargs):
    if self.isEnabledFor(PROCLAMATION_LEVEL):
        self._log(PROCLAMATION_LEVEL, message, args, **kwargs)

logging.Logger.console = _console

logger = logging.getLogger("FlashbackV4")
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(name)s | %(levelname)s | %(message)s")

async def main():
    TIME_WARP_SPEED = 10000 
    bus = MessageBus()
    karma = KarmaLedger()
    reaper = VisualReaper(symbol="BTCUSDT")
    
    strategies_path = "src/strategies"
    judges = JudgeLoader.load_judges_from_folder(strategies_path, bus)
    judges = [j for j in judges if j.name == "Judge_Sovereign_MathV4"]
    
    from src.libraries.indicators.swingmacd.swingmacd_vector import SwingMACD_Vector
    for j in judges:
        if hasattr(j, 'engine'):
            j.engine = SwingMACD_Vector()
            print(f"⚔️ Judge {j.name} upgraded with VECTOR ENGINE.")

    simulator = SovereignExchange("Simulator", bus, initial_balance=3000.0)
    await simulator.reset(initial_usdt=3000.0)
    gate = SovereignGate(bus, executor_live=None, executor_sim=simulator, mode="DEMO", leverage=5.0)
    recorder = JudicialRecorderDB()
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    replay = SovereignReplay("Chronos_Vector", bus, symbol="BTCUSDT", timeframe="5m")
    
    async def fast_trigger(event):
        p = event.payload
        current_price = float(p['close'])
        reaper.add_kline(p)
        simulator.current_prices["BTCUSDT"] = current_price
        await council.convene({"BTCUSDT": current_price}, position=None)
        
        member_votes = []
        for v in council.last_votes:
            member_votes.append({
                "judge": v.judge_name, "direction": v.direction, 
                "confidence": v.confidence, "comment": v.comment
            })
        
        reaper.add_judgment({
            "timestamp": p['timestamp'], "price": current_price,
            "judgment": council.last_judgment, "votes": member_votes
        })

    bus.subscribe("market.ohlcv", fast_trigger)
    
    tasks = [asyncio.create_task(bus.start()), asyncio.create_task(simulator.run()), asyncio.create_task(replay.run())]
    for j in judges: tasks.append(asyncio.create_task(j.run()))
    
    start_date = datetime(2026, 1, 24, 0, 0, 0)
    total_samples = 100 # Quick test
    
    print(f"🚀 Launching Flashback V4 (Vector Edition) | Speed: {TIME_WARP_SPEED}")
    
    await replay.start_warp(speed=TIME_WARP_SPEED, start_date=start_date, max_candles=total_samples)
    
    report_file = reaper.export(f"docs/REPORTS/v4_speed_test_{datetime.now().strftime('%H%M%S')}.json")
    print(f"🏁 DONE. Report: {report_file}")

    for t in tasks: t.cancel()
    await bus.stop()

if __name__ == "__main__":
    asyncio.run(main())
