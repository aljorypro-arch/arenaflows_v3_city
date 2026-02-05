import asyncio
import pandas as pd
import httpx
from datetime import datetime
import json
import sys
import os

# Add project root to path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../"))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.strategies.context_assembler import ContextAssembler

async def fetch_sample_data(limit=500):
    symbol = "BTCUSDT"
    interval = "5m"
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    
    print(f"⏳ Fetching {limit} candles for {symbol}...")
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        data = resp.json()
        
    # Columns: Open Time, Open, High, Low, Close, Volume, Close Time...
    df = pd.DataFrame(data, columns=[
        "open_time", "open", "high", "low", "close", "volume", 
        "close_time", "q_vol", "trades", "tb_base", "tb_quote", "ignore"
    ])
    
    # Convert types
    df["time"] = df["open_time"] # SwingMACD uses 'time' or 'timestamp'
    df["timestamp"] = df["open_time"]
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col])
        
    return df

async def run_test():
    try:
        df = await fetch_sample_data(300)
    except Exception as e:
        print(f"❌ Failed to fetch data: {e}")
        return

    print(f"✅ Loaded {len(df)} candles.")
    
    # Init Assembler
    # We pass None as bus for now as we don't need inter-agent comms for this test
    assembler = ContextAssembler("TestAssembler", bus=None)
    
    print("\n🏛️ Starting Facts Court Session...\n")
    
    history_events = []
    
    # Simulation Loop
    # We need enough initial data for indicators to warm up
    warmup = 50
    
    for i in range(warmup, len(df)):
        # Stream simulation: slice data up to current point
        current_slice = df.iloc[:i+1].copy()
        
        # Process
        case_file = assembler.process_candle(current_slice)
        
        # Check for new facts
        latest_facts = case_file.get("latest_facts", [])
        if latest_facts:
            timestamp = case_file["timestamp"]
            dt = datetime.fromtimestamp(timestamp/1000).strftime('%Y-%m-%d %H:%M')
            print(f"[{dt}] 📝 New Facts Reported in {case_file['case_id']}:")
            for f in latest_facts:
                print(f"   🔹 {f['type']}: {json.dumps(f['payload'])}")
                history_events.append(f)
            print("-" * 50)
            
    print("\n⚖️ Session Adjourned.")
    print(f"Total Facts Recorded: {len(history_events)}")
    
    # --- PHASE 2: LLM AUDIENCE ---
    print("\n👑 SUMMONING THE LOCAL KING (Ollama: arenaflows-trader)...")
    from src.strategies.reasoning_judge import ReasoningJudge
    r_judge = ReasoningJudge()
    
    # Pick a random interesting case from history (e.g. one with a BREAK or FAILURE)
    interesting_cases = [f for f in history_events if f['type'] in ["BREAK", "FAILURE"]]
    
    if interesting_cases:
        # Let's reconstruct the case file for the last interesting event
        last_event = interesting_cases[-1]
        print(f"\nRe-evaluating specific event: {last_event['type']}...")
        
        # Mocking a case file for this event
        mock_case = {
            "case_id": "TEST_CASE_FINAL",
            "timestamp": last_event['timestamp'],
            "latest_facts": [last_event], # Just show the critical fact for now
            "structural_summary": {"note": "Reconstructed context for testing"},
            "active_flags": []
        }
        
        verdict = await r_judge.deliberate(mock_case)
        print("\n⚖️ ROYAL VERDICT:")
        print(f"   Decision: {verdict['verdict']}")
        print(f"   Reasoning: {verdict['reasoning']}")
        print(f"   Evidence: {verdict['evidence']}")
    else:
        print("No interesting events (BREAK/FAILURE) found to quiz the King.")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(run_test())
