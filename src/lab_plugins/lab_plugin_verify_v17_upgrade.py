import asyncio
import os
import sys
from datetime import datetime
import pandas as pd
import sqlite3
import subprocess

# Add project root
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

from src.court2.council import CouncilSession
from src.court2.judges.trend import Judge_Trend
from src.court2.judges.market_maker import Judge_MarketMaker
from src.court.judicial_db import JudicialRecorderDB

def run_forensic(context: dict) -> dict:
    mode = context.get('mode')
    
    if mode == 'verify_upgrade':
        return verify_upgrade()
    elif mode == 'check_nulls':
        return check_nulls()
    else:
        raise ValueError(f"Unknown mode: {mode}")

async def verify_upgrade():
    print("🏛️ Starting Sovereign V17 Verification Trial...")
    
    db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\council_court.db"
    recorder = JudicialRecorderDB(db_path=db_path)
    
    judges = [
        Judge_Trend(weight=4.5),
        Judge_MarketMaker(weight=3.5)
    ]
    
    council = CouncilSession(judges=judges, recorder=recorder)
    
    prices = {"BTCUSDT": 45000.0}
    
    print("🚀 Triggering Council Session...")
    try:
        await council.convene(prices=prices)
        print("✅ Session completed.")
    except Exception as e:
        print(f"❌ Session failed: {e}")

def check_nulls():
    db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\council_court.db"
    
    print("\n🔍 Checking for NULLs in latest record...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM votes ORDER BY id DESC LIMIT 3")
    rows = cursor.fetchall()
    results = {}
    for r in rows:
        results[f"Row ID {r[0]}"] = "✅ Row is clean." if None not in r else "❌ NULL value found in row!"
        print(f"{results[r[0]]}")
    conn.close()
    
    return results

if __name__ == "__main__":
    context = {'mode': 'verify_upgrade'}
    result = asyncio.run(run_forensic(context))
    print(result)