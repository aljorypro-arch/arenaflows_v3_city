import os
import sys
import asyncio
import logging
import importlib
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any
from types import SimpleNamespace

# Setup Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.core.bus import MessageBus, ArenaEvent
from src.agents.replay_agent_v2 import SovereignReplay
from src.core.agent import BaseAgent

# Logging Setup
logging.basicConfig(level=logging.ERROR) # Low noise
logger = logging.getLogger("Tournament")

class TournamentExchange:
    """
    محاكي البورصة الخاص بالبطولة.
    يتعقب الأرصدة والصفقات لكل استراتيجية بشكل منفصل.
    """
    def __init__(self, initial_balance: float = 1000.0):
        self.initial_balance = initial_balance
        self.balances: Dict[str, float] = {}
        self.positions: Dict[str, Dict[str, Any]] = {} # Agent -> Position
        self.trades_log: List[Dict] = []
        self.current_prices: Dict[str, float] = {}

    def register_agent(self, agent_name: str):
        self.balances[agent_name] = self.initial_balance
        self.positions[agent_name] = {"size": 0.0, "entry_price": 0.0, "type": "FLAT"}

    def update_price(self, symbol: str, price: float):
        self.current_prices[symbol] = price

    def process_intent(self, agent_name: str, intent: Dict):
        action = intent.get("action")
        symbol = intent.get("symbol", "BTCUSDT")
        price = self.current_prices.get(symbol, 0.0)
        
        if price == 0: return # No data yet

        pos = self.positions[agent_name]
        
        # 1. LONG Intent
        if action == "BUY" and pos["type"] == "FLAT":
            pos["type"] = "LONG"
            pos["size"] = 1.0 # 1 "Unit" for simplicity
            pos["entry_price"] = price
            # print(f"🟢 [TRADE] {agent_name} | ENTRY LONG at {price}")

        # 2. SHORT Intent (Optional improvement, here we ignore for simplicity or assume flip)
        elif action == "SELL" and pos["type"] == "FLAT":
            pos["type"] = "SHORT"
            pos["size"] = -1.0
            pos["entry_price"] = price

        # 3. EXIT Intent
        elif action == "EXIT" or (action == "BUY" and pos["type"] == "SHORT") or (action == "SELL" and pos["type"] == "LONG"):
            if pos["type"] != "FLAT":
                pnl = 0
                if pos["type"] == "LONG":
                    pnl = price - pos["entry_price"]
                else:
                    pnl = pos["entry_price"] - price
                
                # Normalize PnL based on price (simple return)
                ret_pct = (pnl / pos["entry_price"]) * 100
                self.balances[agent_name] += (ret_pct * (self.initial_balance/100)) # Simple impact
                
                self.trades_log.append({
                    "agent": agent_name,
                    "type": pos["type"],
                    "entry": pos["entry_price"],
                    "exit": price,
                    "ret_pct": ret_pct,
                    "timestamp": datetime.now()
                })
                # print(f"🔴 [TRADE] {agent_name} | EXIT {pos['type']} at {price} | PnL: {ret_pct:.2f}%")
                
                # Reset
                pos["type"] = "FLAT"
                pos["size"] = 0.0
                pos["entry_price"] = 0.0

    def get_stats(self) -> List[Dict]:
        stats = []
        for agent, balance in self.balances.items():
            agent_trades = [t for t in self.trades_log if t["agent"] == agent]
            wins = [t for t in agent_trades if t["ret_pct"] > 0]
            
            stats.append({
                "Strategy": agent,
                "Final Balance": round(balance, 2),
                "ROI %": round(((balance - self.initial_balance) / self.initial_balance) * 100, 2),
                "Trades": len(agent_trades),
                "Win Rate": f"{(len(wins)/len(agent_trades)*100):.1f}%" if agent_trades else "0%"
            })
        return sorted(stats, key=lambda x: x["Final Balance"], reverse=True)

class TournamentMission:
    def __init__(self, data_candles: int = 2000):
        self.bus = MessageBus()
        self.exchange = TournamentExchange()
        self.replay = SovereignReplay("Chronos", self.bus, symbol="BTCUSDT", timeframe="5m")
        self.data_candles = data_candles
        self.agents: List[BaseAgent] = []

    async def discover_strategies(self):
        """تحميل جميع الاستراتيجيات آلياً من src/agents."""
        import glob
        files = glob.glob("src/agents/strategy_*.py")
        
        for f in files:
            mod_path = f.replace(".py", "").replace("/", ".").replace("\\", ".")
            try:
                module = importlib.import_module(mod_path)
                # البحث عن الكلاس الذي يبدأ بـ Strategy_
                for name, obj in module.__dict__.items():
                    if isinstance(obj, type) and name.startswith("Strategy_"):
                        agent = obj(name.replace("Strategy_", ""), self.bus)
                        agent.simulation_mode = True
                        
                        # Mocking position interface to return dynamic stats from TournamentExchange
                        async def mock_get_position(symbol, agent_name=agent.name):
                            p = self.exchange.positions[agent_name]
                            return SimpleNamespace(size=p["size"], entry_price=p["entry_price"])
                        
                        agent.market.get_position = mock_get_position
                        
                        self.agents.append(agent)
                        self.exchange.register_agent(agent.name)
                        # print(f"⚔️ Registered: {agent.name}")
            except Exception as e:
                print(f"❌ Failed to load {f}: {e}")

    async def run(self):
        print(f"\n🏟️ THE GREAT SOVEREIGN TOURNAMENT STARTING...")
        print(f"📊 Benchmarking {len(self.agents)} strategies over {self.data_candles} candles (5m)...")
        
        # Start core loops
        bus_task = asyncio.create_task(self.bus.start())
        await self.replay.setup()
        for a in self.agents:
            await a.run()

        # Listen to intents and prices
        async def on_intent(event):
            self.exchange.process_intent(event.sender, event.payload)
        
        async def on_price(event):
            self.exchange.update_price("BTCUSDT", event.payload["close"])

        self.bus.subscribe("court.intent", on_intent)
        self.bus.subscribe("market.ohlcv", on_price)

        # Time Warp
        await self.replay.start_warp(speed=300, max_candles=self.data_candles)
        
        # Leaderboard
        print("\n🏆 --- TOURNAMENT LEADERBOARD --- 🏆")
        print("{:<25} | {:<10} | {:<10} | {:<8} | {:<8}".format("Strategy", "Balance", "ROI %", "Trades", "WR"))
        print("-" * 70)
        
        for s in self.exchange.get_stats():
            print("{:<25} | {:<10} | {:<10} | {:<8} | {:<8}".format(
                s["Strategy"], s["Final Balance"], s["ROI %"], s["Trades"], s["Win Rate"]
            ))
        
        print("\n✅ Tournament Complete.")
        
        # Top 3 recommendation
        top_3 = self.exchange.get_stats()[:3]
        print(f"\n🔥 TOP 3 RECOMMENDATION: {[s['Strategy'] for s in top_3]}")

if __name__ == "__main__":
    mission = TournamentMission()
    async def main():
        await mission.discover_strategies()
        await mission.run()
    
    asyncio.run(main())
