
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
logger = logging.getLogger("Forge_TriadBattle_Multi")
logger.setLevel(logging.INFO)

# ==========================================
# ⚙️ SETTINGS (Multi-Asset Battle)
# ==========================================
SYMBOLS = ["BTCUSDT", "ETHUSDT"] 
DAYS_BACK = 7 
BUFFER_SIZE = 200 

TARGET_JUDGES = [
    "Strategy_JudgeTrendFlow",     
    "Strategy_SovereignRubberBand",
    "Strategy_SovereignStructure"  
]

async def fetch_recent_data(symbol: str, interval: str, days: int):
    now = datetime.now(timezone.utc)
    start_time = now - timedelta(days=days)
    end_time = now 
    
    logger.info(f"⏳ جلب بيانات {symbol}...")
    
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
                    print(f"   >> {symbol}: {len(all_klines)} candles...", end='\r')
                    await asyncio.sleep(0.05)
                else: break
            except: break
                
    print(f"\n✅ {symbol}: Ready. ({len(all_klines)} candles)")
    return all_klines

async def activate_judges(bus):
    logger.info("🏛️ استدعاء المتبارين ( The Triad )...")
    strategies_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../strategies"))
    judges = JudgeLoader.load_judges_from_folder(strategies_dir, bus)
    
    selected_judges = [j for j in judges if j.name in TARGET_JUDGES]
    for j in selected_judges: await j.run()
    return selected_judges

class Portfolio:
    def __init__(self, initial_capital=3000, risk_per_trade=0.10):
        self.initial_capital = initial_capital
        # Account per Judge
        self.accounts = {j: initial_capital for j in TARGET_JUDGES}
        self.histories = {j: [] for j in TARGET_JUDGES}
        # Position per Judge per Symbol 
        # { "JudgeA": { "BTC": {...}, "ETH": {...} } }
        self.positions = {j: {} for j in TARGET_JUDGES} 
        self.risk_pct = risk_per_trade
        self.commission = 0.0004

    def execute(self, judge_name, symbol, action, price, reason, timestamp):
        # We share balance across symbols for the judge? Or separate?
        # Usually one account per strategy covering multiple assets.
        balance = self.accounts[judge_name]
        pos = self.positions[judge_name].get(symbol)
        
        # 1. OPEN
        if pos is None and action in ['BUY', 'SELL']:
            # Allocating 10% of current balance per trade
            allocation = balance * self.risk_pct
            quantity = allocation / price
            cost = allocation * self.commission
            self.accounts[judge_name] -= cost
            
            self.positions[judge_name][symbol] = {
                "size": quantity, "entry_price": price, "direction": action,
                "entry_time": timestamp
            }

        # 2. CLOSE
        elif pos is not None:
            should_close = False
            if action == 'EXIT': should_close = True
            if pos['direction'] == 'BUY' and action == 'SELL': should_close = True
            if pos['direction'] == 'SELL' and action == 'BUY': should_close = True
            
            if should_close:
                entry = pos['entry_price']
                size = pos['size']
                direction = pos['direction']
                
                raw_pnl = (price - entry) * size if direction == 'BUY' else (entry - price) * size
                net_pnl = raw_pnl - (size * price * self.commission)
                
                self.accounts[judge_name] += net_pnl
                self.histories[judge_name].append({
                    "symbol": symbol, "direction": direction, "pnl": net_pnl,
                    "entry_time": pos['entry_time'], "exit_time": timestamp
                })
                
                self.positions[judge_name][symbol] = None
                
                # Flip
                if action in ['BUY', 'SELL'] and action != direction:
                    self.execute(judge_name, symbol, action, price, reason, timestamp)

async def start_battle():
    print("\n" + "="*60)
    print(f"⚔️ SOVEREIGN BATTLE ROYALE (Multi-Asset: {SYMBOLS})")
    print(f"   Duration: 7 Days | Judges: {len(TARGET_JUDGES)}")
    print("="*60)
    
    portfolio = Portfolio()
    bus = MessageBus()
    asyncio.create_task(bus.start())
    
    judges = await activate_judges(bus)
    if not judges: return

    # 1. Fetch & Merge
    all_candles = []
    
    for sym in SYMBOLS:
        klines = await fetch_recent_data(sym, "5m", DAYS_BACK)
        for k in klines:
            all_candles.append({
                "ts": k[0],
                "payload": {
                    "symbol": sym, "timeframe": "5m",
                    "timestamp": datetime.fromtimestamp(k[0]/1000, tz=timezone.utc).isoformat(),
                    "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
                    "is_closed": True
                }
            })
            
    # Sort by time
    print(f"\n🧩 Merging {len(all_candles)} candles...")
    all_candles.sort(key=lambda x: x["ts"])
    
    print(f"🔔 BATTLE STARTING...")
    
    processed = 0
    buffer_ready = False
    
    for i, item in enumerate(all_candles):
        payload = item["payload"]
        sym = payload["symbol"]
        ts = item["ts"]
        
        await bus.publish("market.ohlcv", payload, "Refboard", 1)
        await asyncio.sleep(0)
        
        current_time = datetime.fromtimestamp(ts/1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        PROCESSED = i + 1
        
        # Simple buffer logic: wait until we process enough initial candles total
        # Ideally request buffer per symbol but for sim simplification just wait global count
        if i < BUFFER_SIZE * len(SYMBOLS): continue
        if not buffer_ready:
            for j in judges: await j.run()
            print("🔔 Judges entering the arena...")
            buffer_ready = True

        for judge in judges:
            try:
                # Ask verdict SPECIFIC to this symbol update
                # Strategies need to filter their logic by symbol
                v = await judge.get_verdict(sym)
                if v['direction'] != 'WAIT':
                     portfolio.execute(judge.name, sym, v['direction'], payload['close'], v['comment'], current_time)
            except: pass
            
        if i % 1000 == 0: print(f"   Round {i} complete...", end='\r')

    print("\n" + "="*60)
    print("🏆 FINAL SCOREBOARD (Multi-Asset)")
    print("="*60)
    
    ranked = sorted(portfolio.accounts.items(), key=lambda x: x[1], reverse=True)
    
    for rank, (name, balance) in enumerate(ranked, 1):
        pnl = balance - 3000
        pnl_pct = (pnl / 3000) * 100
        trades = len(portfolio.histories[name])
        wins = len([t for t in portfolio.histories[name] if t['pnl'] > 0])
        wr = (wins/trades*100) if trades > 0 else 0
        
        medal = "🥇" if rank==1 else "🥈" if rank==2 else "🥉"
        if pnl < 0: medal = "💀"
        
        print(f"{medal} {rank}. {name}")
        print(f"    Balance: ${balance:.2f} | PnL: {pnl_pct:+.2f}% | Trades: {trades} | WR: {wr:.1f}%")
        print("-" * 30)

    print("\n🧹 Battle Concluded.")

if __name__ == "__main__":
    asyncio.run(start_battle())
