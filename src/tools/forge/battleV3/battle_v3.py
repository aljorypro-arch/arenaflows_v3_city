
import asyncio
import sys
import os
import logging
import httpx
from datetime import datetime, timedelta, timezone
import pandas as pd
import math
import json

# إضافة مسار المشروع (Root)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.core.bus import MessageBus
# Fix: Import from Production Throne (src/strategies)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))
from src.strategies.active.Judge_Sovereign_Math import Judge_Sovereign_Math

# إعداد السجلات
logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(name)s:%(message)s')
logger = logging.getLogger("Forge_Battle_Math")

# ==========================================
# ⚙️ SETTINGS (V3 Monolith Configuration)
# ==========================================
SYMBOL = "BTCUSDT"
TIMEFRAME = "5m"
DAYS_BACK = 10             
BUFFER_SIZE = 200 

async def fetch_recent_data(symbol: str, interval: str, days: int):
    now = datetime.now(timezone.utc)
    start_time = now - timedelta(days=days)
    end_time = now 
    
    logger.info(f"⏳ جلب بيانات آخر {days} أيام (V3 Protocol) لرمز {symbol}...")
    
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
                    print(f"   >> {symbol}: {len(all_klines)} candles total...", end='\r')
                    await asyncio.sleep(0.1)
                else: break
            except Exception as e:
                print(f"❌ Fetch Error: {e}")
                break
                
    print(f"\n✅ {symbol}: Ready. ({len(all_klines)} candles)")
    return all_klines

class MockMarket:
    def __init__(self, portfolio, judge_name):
        self.portfolio = portfolio
        self.judge_name = judge_name
        
    async def get_position(self, symbol):
        pos_data = self.portfolio.positions[self.judge_name].get(symbol)
        class PositionObj:
            def __init__(self, size):
                self.size = abs(size)
                self.amount = size 
        if pos_data:
            return PositionObj(pos_data['size'] if pos_data['direction'] == 'BUY' else -pos_data['size'])
        return PositionObj(0.0)

class Portfolio:
    def __init__(self, initial_capital=1000, risk_per_trade=0.98, commission=0.0004):
        self.initial_capital = initial_capital
        self.accounts = {"Judge_Sovereign_Math": initial_capital}
        self.histories = {"Judge_Sovereign_Math": []}
        self.positions = {"Judge_Sovereign_Math": {}} 
        self.risk_pct = risk_per_trade
        self.commission = commission

    def execute(self, judge_name, symbol, action, price, reason, timestamp):
        balance = self.accounts[judge_name]
        current_pos = self.positions[judge_name].get(symbol)
        
        # 1. OPEN
        if current_pos is None and action in ['BUY', 'SELL', 'LONG', 'SHORT']:
            direction = 'BUY' if action in ['BUY', 'LONG'] else 'SELL'
            allocation = balance * self.risk_pct
            quantity = allocation / price
            cost = allocation * self.commission
            self.accounts[judge_name] -= cost
            
            self.positions[judge_name][symbol] = {
                "size": quantity, "entry_price": price, "direction": direction,
                "entry_time": timestamp
            }

        # 2. CLOSE
        elif current_pos is not None:
            should_close = False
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
                
                if req_action in ['BUY', 'SELL'] and req_action != direction:
                    self.execute(judge_name, symbol, action, price, reason, timestamp)

async def start_battle_v3():
    print("\n" + "="*60)
    print(f"⚔️ SOVEREIGN MATH BATTLE (Al-Wetra Protocol)")
    print(f"   Architecture: Math Sovereign (Vector Analysis)")
    print("="*60)
    
    portfolio = Portfolio(initial_capital=1000, risk_per_trade=0.98)
    bus = MessageBus()
    asyncio.create_task(bus.start())
    
    judge_v3 = Judge_Sovereign_Math("Judge_Sovereign_Math", bus)
    judge_v3.market = MockMarket(portfolio, judge_v3.name)
    await judge_v3.run()
    
    print(f"✨ Math Sovereign Active: {judge_v3.name}")

    # 1. Fetch
    days = 10
    raw_klines = []
    dump_file = os.path.join(os.path.dirname(__file__), "battle_data_dump.json")
    
    # Check if we can reuse previous dump to save time? User said fresh V3, let's fetch fresh.
    # Actually, API limits might be annoying. If `d:\SovereignCanvas\arenaflows_v2_city\src\lab\forge\battleV2\battle_data_dump.json` exists, maybe copy it?
    # But user wants "NO DEPENDENCIES". Fetching fresh is cleaner.
    
    raw_klines = await fetch_recent_data("BTCUSDT", "5m", days)
    
    print(f"\n🔔 BATTLE V3 STARTING... ({len(raw_klines)} rounds)")
    
    # Save Data locally
    with open(dump_file, "w") as f:
        json.dump(raw_klines, f)
    
    wave_dump = []
    
    # LOG FILE
    log_file_path = os.path.join(os.path.dirname(__file__), "sovereign_v3_gems.log")
    with open(log_file_path, "w", encoding="utf-8") as f:
        f.write(f"SOVEREIGN V3 GEMS LOG - STARTED AT {datetime.now()}\n")
        f.write("-" * 50 + "\n")
    
    for i, k in enumerate(raw_klines):
        ts = k[0]
        payload = {
            "symbol": "BTCUSDT", "timeframe": "5m", 
            "timestamp": datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).isoformat(),
            "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
            "is_closed": True
        }
        
        await bus.publish("market.ohlcv", payload, "Refboard", 1)
        await asyncio.sleep(0) # Let bus process
        
        current_time = datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        
        if i + 1 >= BUFFER_SIZE:
             try:
                 v = await judge_v3.get_verdict("BTCUSDT")
                 
                 comment = v.get('comment', '')
                 direction = v.get('direction', 'WAIT')
                 
                 # Terminal
                 if direction != 'WAIT':
                      print(f"[{current_time}] ⚖️ {judge_v3.name} -> {direction} | {comment}")
                 
                 # File
                 with open(log_file_path, "a", encoding="utf-8") as lf:
                     lf.write(f"[{current_time}] {direction}: {comment}\n")

                 # Execution
                 if direction != 'WAIT':
                     portfolio.execute(judge_v3.name, "BTCUSDT", direction, payload['close'], comment, current_time)
                 
                 # Wave Visualization
                 if 'debug_waves' in v:
                     wave_info = v['debug_waves']
                     wave_info['timestamp'] = ts
                     wave_info['time_str'] = current_time
                     wave_dump.append(wave_info)
             
             except Exception as e:
                 print(f"❌ CRASH V3: {e}")

        if i % 100 == 0: print(f"   Round {i} complete...", end='\r')

    print("\n" + "="*60 + "\n🏆 FINAL SCOREBOARD (V3 MONOLITH)\n" + "="*60)

    # FORCE CLOSE
    final_price = raw_klines[-1][4]
    final_time = datetime.fromtimestamp(raw_klines[-1][0] / 1000.0, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
    
    pos = portfolio.positions[judge_v3.name].get("BTCUSDT")
    if pos:
        print(f"⚠️ Force Closing Open Position for {judge_v3.name} at {final_price}")
        portfolio.execute(judge_v3.name, "BTCUSDT", "EXIT", float(final_price), "Force Close", final_time)
    
    balance = portfolio.accounts[judge_v3.name]
    pnl_pct = ((balance - portfolio.initial_capital) / portfolio.initial_capital) * 100
    trades = len(portfolio.histories[judge_v3.name])
    wins = len([t for t in portfolio.histories[judge_v3.name] if t['pnl'] > 0])
    wr = (wins/trades*100) if trades > 0 else 0
    medal = "🥇" if pnl_pct > 0 else "💀"
    print(f"{medal} {judge_v3.name}: Balance ${balance:.2f} ({pnl_pct:+.2f}%) | Trades: {trades} | WR: {wr:.1f}%")

    print("\n🧹 Battle V3 Concluded.")
    
    # Dump Trades
    trades_dump_file = os.path.join(os.path.dirname(__file__), "battle_trades_dump_v3.json")
    with open(trades_dump_file, "w") as f:
        json.dump(portfolio.histories[judge_v3.name], f)
    print(f"💾 Trades Dumped to: {trades_dump_file}")
    
    # Dump Waves
    waves_dump_file = os.path.join(os.path.dirname(__file__), "battle_waves_number_v3.json")
    with open(waves_dump_file, "w") as f:
        json.dump(wave_dump, f)
    print(f"🌊 Waves Dumped to: {waves_dump_file}")

    # Copy renderer to V3 folder to allow rendering
    renderer_src = os.path.join(os.path.dirname(__file__), "../battleV2/render_dump_chart.py")
    renderer_dst = os.path.join(os.path.dirname(__file__), "render_dump_chart.py")
    
    if os.path.exists(renderer_src):
        with open(renderer_src, "r") as s:
            content = s.read()
            # Adjust filenames in renderer if needed?
            # The renderer usually reads 'battle_waves_number.json'. V3 saves 'battle_waves_number_v3.json'.
            # We need to hack the renderer or save as the default name. 
            # I saved as '_v3.json'. I should patch the renderer content or just update run_v3 to save as default name 
            # to make it easier for the renderer logic if it's hardcoded.
            # But wait, I can edit the renderer string before writing.
            content = content.replace("battle_waves_number.json", "battle_waves_number_v3.json")
            content = content.replace("battle_trades_dump.json", "battle_trades_dump_v3.json")
        
        with open(renderer_dst, "w") as d:
            d.write(content)
            
        print(f"🎨 Generating HTML Chart...")
        import subprocess
        subprocess.run([sys.executable, renderer_dst])

if __name__ == "__main__":
    asyncio.run(start_battle_v3())
