
import asyncio
import sys
import os
import logging
import httpx
from datetime import datetime, timedelta, timezone
import pandas as pd
import math
import json

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.core.bus import MessageBus
from src.court.judge_loader import JudgeLoader

# إعداد السجلات
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger("Forge_TriadBattle")
logger.setLevel(logging.INFO)

# ==========================================
# ⚙️ SETTINGS (Battle Configuration)
# ==========================================
# CONFIGURATION
SYMBOL = "BTCUSDT"
TIMEFRAME = "5m"
DAYS_BACK = 10  # 1 Day Battle (24 Hours)
BUFFER_SIZE = 200 

TARGET_JUDGES = [
    "Strategy_SovereignRubberBand_v2" # 🏹 The Rubber Master (Solo Test)
]

async def fetch_recent_data(symbol: str, interval: str, days: int):
    now = datetime.now(timezone.utc)
    start_time = now - timedelta(days=days)
    end_time = now 
    
    logger.info(f"⏳ جلب بيانات آخر {days} أيام لرمز {symbol}...")
    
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
                    await asyncio.sleep(0.2)
                else: break
            except: break
                
    print(f"\n✅ {symbol}: Ready. ({len(all_klines)} candles)")
    return all_klines

class MockMarket:
    def __init__(self, portfolio, judge_name):
        self.portfolio = portfolio
        self.judge_name = judge_name
        
    async def get_position(self, symbol):
        # Return an object that mimics the real exchange position object
        # It needs 'size' (float) and 'amount' (float)
        pos_data = self.portfolio.positions[self.judge_name].get(symbol)
        
        class PositionObj:
            def __init__(self, size):
                self.size = abs(size)
                self.amount = size # Signed size (+ for Long, - for Short)
                
        if pos_data:
            return PositionObj(pos_data['size'] if pos_data['direction'] == 'BUY' else -pos_data['size'])
        return PositionObj(0.0)

async def activate_judges(bus, portfolio):
    logger.info("🏛️ استدعاء المتبارين (The Triad)...")
    strategies_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../strategies"))
    judges = JudgeLoader.load_judges_from_folder(strategies_dir, bus)
    
    selected_judges = [j for j in judges if j.name in TARGET_JUDGES]
    
    # Inject MockMarket
    for j in selected_judges: 
        j.market = MockMarket(portfolio, j.name) # 💉 Injection!
        await j.run()
        
    logger.info(f"✨ المقاتلون: {[j.name for j in selected_judges]}")
    return selected_judges

class Portfolio:
    def __init__(self, initial_capital=1000, risk_per_trade=0.98, commission=0.0004):
        self.initial_capital = initial_capital
        # Each judge gets an equal slice of the total 3000 (so 1000 each)
        self.accounts = {j: initial_capital for j in TARGET_JUDGES}
        self.histories = {j: [] for j in TARGET_JUDGES}
        self.positions = {j: {} for j in TARGET_JUDGES} # judge -> symbol -> pos
        self.risk_pct = risk_per_trade
        self.commission = commission

    def execute(self, judge_name, symbol, action, price, reason, timestamp):
        # We track each judge separately
        balance = self.accounts[judge_name]
        current_pos = self.positions[judge_name].get(symbol)
        
        # 1. OPEN
        if current_pos is None and action in ['BUY', 'SELL', 'LONG', 'SHORT']:
            # Normalizing Actions
            direction = 'BUY' if action in ['BUY', 'LONG'] else 'SELL'
            
            allocation = balance * self.risk_pct
            quantity = allocation / price
            cost = allocation * self.commission
            self.accounts[judge_name] -= cost
            
            self.positions[judge_name][symbol] = {
                "size": quantity, "entry_price": price, "direction": direction,
                "entry_time": timestamp
            }
            # print(f"   [{judge_name}] {direction} {symbol} @ {price:.2f}")

        # 2. CLOSE
        elif current_pos is not None:
            should_close = False
            
            # Normalize Direction
            pos_direction = current_pos['direction']
            req_action = 'BUY' if action in ['BUY', 'LONG'] else 'SELL' if action in ['SELL', 'SHORT'] else 'EXIT'
            
            if action == 'EXIT': should_close = True
            if pos_direction == 'BUY' and req_action == 'SELL': should_close = True
            if pos_direction == 'SELL' and req_action == 'BUY': should_close = True
            
            if should_close:
                entry = current_pos['entry_price']
                size = current_pos['size']
                direction = current_pos['direction']
                
                raw_pnl = (price - entry) * size if direction == 'BUY' else (entry - price) * size
                net_pnl = raw_pnl - (size * price * self.commission)
                
                self.accounts[judge_name] += net_pnl
                self.histories[judge_name].append({
                    "symbol": symbol, "direction": direction, "pnl": net_pnl,
                    "entry_time": current_pos['entry_time'], "exit_time": timestamp
                })
                
                self.positions[judge_name][symbol] = None
                
                # Stop & Reverse Logic
                # If the action was a flip (not just EXIT), opens new trade
                if req_action in ['BUY', 'SELL'] and req_action != direction:
                    self.execute(judge_name, symbol, action, price, reason, timestamp)

async def start_battle():
    print("\n" + "="*60)
    print(f"⚔️ SOVEREIGN BATTLE ROYALE (1 Asset: BTCUSDT)")
    print(f"   Duration: {DAYS_BACK} Days | Judges: {len(TARGET_JUDGES)}")
    print(f"   Capital: $3000 ($1000 per Judge) | Risk: 98%")
    print("="*60)
    
    portfolio = Portfolio(initial_capital=1000, risk_per_trade=0.98)
    bus = MessageBus()
    asyncio.create_task(bus.start())
    
    # Pass portfolio to activate_judges so we can link them
    judges = await activate_judges(bus, portfolio)
    if not judges: return

    # 1. Fetch
    raw_klines = await fetch_recent_data("BTCUSDT", "5m", DAYS_BACK)
    
    print(f"\n🔔 BATTLE STARTING... ({len(raw_klines)} rounds)")
    
    # DUMP DATA FOR INSPECTION
    dump_file = "battle_data_dump.json"
    with open(dump_file, "w") as f:
        json.dump(raw_klines, f)
    print(f"💾 Data Dumped to: {os.path.abspath(dump_file)}")
    
    processed = 0
    
    for i, k in enumerate(raw_klines):
        ts = k[0]
        payload = {
            "symbol": "BTCUSDT",
            "timeframe": "5m", 
            "timestamp": datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).isoformat(),
            "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
            "is_closed": True
        }
        
        await bus.publish("market.ohlcv", payload, "Refboard", 1)
        await asyncio.sleep(0) 
        
        current_time = datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        PROCESSED = i + 1
        
        # Buffer
        if PROCESSED < BUFFER_SIZE: continue
        if PROCESSED == BUFFER_SIZE: 
            for j in judges: await j.run()
            print("🔔 Judges entering the arena...")

        # Ask Verdicts
        for judge in judges:
            try:
                v = await judge.get_verdict("BTCUSDT")
                if v['direction'] != 'WAIT':
                     portfolio.execute(judge.name, "BTCUSDT", v['direction'], payload['close'], v['comment'], current_time)
            except Exception as e:
                print(f"❌ CRASH {judge.name}: {e}")

        if i % 100 == 0: print(f"   Round {i} complete... ({(i/len(raw_klines)*100):.1f}%)")

    print("\n" + "="*60)
    print("🏆 FINAL SCOREBOARD (Balance from $3000)")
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

    # 4. Dump Trades & Visualize
    trades_dump_file = "battle_trades_dump.json"
    with open(trades_dump_file, "w") as f:
        # Convert histories to list of events
        all_trades = []
        for judge, history in portfolio.histories.items():
            for t in history:
                t['judge'] = judge
                all_trades.append(t)
        json.dump(all_trades, f)
    
    print(f"💾 Trades Dumped to: {os.path.abspath(trades_dump_file)}")
    
    # Auto-Render
    renderer_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "render_dump_chart.py"))
    if os.path.exists(renderer_path):
        print(f"🎨 Generating HTML Chart...")
        import subprocess
        subprocess.run([sys.executable, renderer_path])
    else:
        print(f"⚠️ Renderer not found at {renderer_path}")

if __name__ == "__main__":
    asyncio.run(start_battle())
