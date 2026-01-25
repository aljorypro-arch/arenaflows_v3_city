
import asyncio
import sys
import os
import logging
import httpx
from datetime import datetime, timedelta, timezone
import pandas as pd
import math
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.core.bus import MessageBus
from src.court.judge_loader import JudgeLoader

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger("Forge_WarRoom")
logger.setLevel(logging.INFO)

# ==========================================
# ⚙️ SETTINGS (War Room Configuration)
# ==========================================
SYMBOLS = ["BTCUSDT"] 
TARGET_DATE = "2025-10-10" # Day of Fire (The Crash)
BUFFER_SIZE = 750

# ⚔️ THE FRONTS (Separation of Powers) ⚔️
BEAR_FRONT = ["Strategy_SovereignDerivatives", "Strategy_SovereignStructure"]
BULL_FRONT = ["Strategy_SovereignKeltner", "Strategy_SovereignStructure"] # Structure plays both sides (The Swing)
SPECIAL_FORCES = ["Strategy_SovereignRubberBand"] # Mean Reversion Specialist

async def fetch_historical_klines(symbol: str, interval: str, target_date_str: str):
    target_dt = datetime.strptime(target_date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    start_time = target_dt - timedelta(days=2) 
    end_time = target_dt + timedelta(days=1, hours=4)
    logger.info(f"⏳ جلب بيانات الجبهة ({target_date_str}) لرمز {symbol}...")
    all_klines = []
    current_start = int(start_time.timestamp() * 1000)
    final_end = int(end_time.timestamp() * 1000)
    async with httpx.AsyncClient() as client:
        while current_start < final_end:
            url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit=1000&startTime={current_start}"
            try:
                resp = await client.get(url, timeout=10)
                if resp.status_code == 200:
                    batch = resp.json()
                    if not batch: break
                    all_klines.extend(batch)
                    last_close_time = batch[-1][6]
                    current_start = last_close_time + 1
                    print(f"   >> {symbol}: تم جلب {len(batch)} شمعة.. (Total: {len(all_klines)})", end='\r')
                else: break
            except Exception: break
    print(f"\n✅ {symbol}: جاهز للمعركة. المجموع: {len(all_klines)} شمعة.")
    return all_klines

async def activate_judges(bus):
    logger.info("🏛️ استدعاء الجنرالات...")
    strategies_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../strategies"))
    judges = JudgeLoader.load_judges_from_folder(strategies_dir, bus)
    # Filter only relevant ones
    relevant = set(BEAR_FRONT + BULL_FRONT + SPECIAL_FORCES)
    selected_judges = [j for j in judges if j.name in relevant]
    for j in selected_judges: await j.run()
    return selected_judges

class WarRoomPortfolio:
    def __init__(self, initial_capital=3000):
        self.initial_capital = initial_capital
        self.balance = initial_capital
        self.commission = 0.0004
        self.positions = {} 
        self.history = []
        
    def execute_order(self, symbol, action, price, timestamp, source_front):
        pos = self.positions.get(symbol)
        
        # OPEN
        if pos is None and action in ['BUY', 'SELL']:
            size = (self.balance * 0.15) / price # Aggressive 15% allocation
            cost = (self.balance * 0.15) * self.commission
            self.balance -= cost
            self.positions[symbol] = {"size": size, "entry_price": price, "direction": action, "entry_time": timestamp, "front": source_front}
            print(f"   ⚔️ [EXECUTION] {action} {symbol} @ {price:.2f} | Front: {source_front}")

        # CLOSE
        elif pos is not None:
            # Check if this front has authority to close another front's trade?
            # For simplicity: ANY valid opposing signal closes the trade
            should_close = False
            if action == 'EXIT': should_close = True
            if pos['direction'] == 'BUY' and action == 'SELL': should_close = True
            if pos['direction'] == 'SELL' and action == 'BUY': should_close = True
            
            if should_close:
                entry = pos['entry_price']
                size = pos['size']
                direction = pos['direction']
                raw_pnl = (price - entry) * size if direction == 'BUY' else (entry - price) * size
                exit_cost = (size * price) * self.commission
                net_pnl = raw_pnl - exit_cost
                
                self.balance += net_pnl
                win_loss = "✅ WIN" if net_pnl > 0 else "❌ LOSS"
                print(f"   🏳️ [CLOSE] {symbol} {direction} PnL: {net_pnl:+.2f}$ ({win_loss}) | Bal: {self.balance:.2f}$")
                self.positions[symbol] = None
                
                # Flip
                if action in ['BUY', 'SELL'] and action != direction:
                     self.execute_order(symbol, action, price, timestamp, source_front)

async def start_war_room():
    print("\n" + "="*60)
    print(f"⚔️ SOVEREIGN WAR ROOM (Separation of Powers)")
    print(f"   Bear Front: {BEAR_FRONT}")
    print(f"   Bull Front: {BULL_FRONT}")
    print(f"   Target: {TARGET_DATE}")
    print("="*60)
    
    bus = MessageBus()
    asyncio.create_task(bus.start())
    portfolio = WarRoomPortfolio()
    judges = await activate_judges(bus)
    
    # Organize Judges by Name for fast lookup
    generals = {j.name: j for j in judges}
    
    klines = await fetch_historical_klines(SYMBOLS[0], "1m", TARGET_DATE)
    processed_count = 0
    
    for i, k in enumerate(klines):
        ts = k[0]
        dt = datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc)
        payload = {
            "symbol": SYMBOLS[0], "timeframe": "1m", 
            "timestamp": dt.isoformat(),
            "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
            "is_closed": True
        }
        
        await bus.publish("market.ohlcv", payload, "TimeTraveller", 1)
        await asyncio.sleep(0)
        processed_count += 1
        
        if processed_count < BUFFER_SIZE: 
            if processed_count % 200 == 0: print(f"   [Loading Intel] {processed_count}...", end='\r')
            continue
            
        current_time_str = dt.strftime("%Y-%m-%d %H:%M")
        current_price = payload["close"]
        
        # ---------------------------
        # 🧠 THE WAR ROOM LOGIC
        # ---------------------------
        
        # 1. Gather Intelligence
        signals = {}
        for j in judges:
            v = await j.get_verdict(SYMBOLS[0])
            signals[j.name] = v.get('direction', 'WAIT')

        final_order = "WAIT"
        executing_front = ""

        # 2. Bear Front Analysis (Independent)
        bear_votes = [signals.get(name) for name in BEAR_FRONT if name in signals]
        # If ANY Bear General says SELL, and NO ONE says BUY in the Bear Front
        if 'SELL' in bear_votes and 'BUY' not in bear_votes:
            final_order = "SELL"
            executing_front = "🐻 Bear Front"
            
        # 3. Bull Front Analysis (Independent)
        bull_votes = [signals.get(name) for name in BULL_FRONT if name in signals]
        if 'BUY' in bull_votes and 'SELL' not in bull_votes:
            # Conflict Check: If Bear Front said SELL, who wins?
            # In a crash, Momentum (Bear) usually wins.
            # Simple Logic: If active conflict, WAIT (Fog of War).
            if final_order == "SELL": 
                final_order = "WAIT" 
            else:
                final_order = "BUY"
                executing_front = "🐂 Bull Front"

        # 4. Special Forces (RubberBand) - The Reinforcement
        # Can force an exit or a counter-trend entry if Extreme
        rubber_sig = signals.get("Strategy_SovereignRubberBand")
        if rubber_sig == "BUY": # Extreme Dip Buy
            if final_order == "SELL": 
                # RubberBand detects bottom -> Close Short!
                portfolio.execute_order(SYMBOLS[0], "EXIT", current_price, current_time_str, "🪢 Special Forces (Cover)")
                final_order = "WAIT" # Don't flip long yet, just exit
            elif final_order == "WAIT":
                # Sniper Entry
                 final_order = "BUY"
                 executing_front = "🪢 Special Forces (Snipe)"
        
        # Execute Final Command
        if final_order != "WAIT":
            portfolio.execute_order(SYMBOLS[0], final_order, current_price, current_time_str, executing_front)

    print("\n" + "="*60)
    print(f"🏁 WAR ROOM REPORT")
    print(f"Final Balance: ${portfolio.balance:.2f}")
    print(f"PnL: {((portfolio.balance - 3000)/3000)*100:.2f}%")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(start_war_room())
