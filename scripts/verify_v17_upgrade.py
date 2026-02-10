
import asyncio
import os
import sys
from datetime import datetime
import pandas as pd

# Add project root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.court2.council import CouncilSession
from src.court2.judges.trend import Judge_Trend
from src.court2.judges.market_maker import Judge_MarketMaker
from src.strategies.active.Judge_Sovereign_Fusion import Judge_Sovereign_Fusion
from src.court.judicial_db import JudicialRecorderDB

async def verify_upgrade():
    print("🏛️ Starting Sovereign V17 Verification Trial...")
    
    db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\council_court.db"
    recorder = JudicialRecorderDB(db_path=db_path)
    
    judges = [
        Judge_Sovereign_Fusion("FusionJudge"),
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

    print("\n🔍 Checking for NULLs in latest record...")
    import sqlite3
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM votes ORDER BY id DESC LIMIT 3")
    rows = cursor.fetchall()
    for r in rows:
        print(f"Row ID {r[0]}: {r}")
        if None in r:
            print("❌ NULL value found in row!")
        else:
            print("✅ Row is clean.")
    conn.close()

if __name__ == "__main__":
    asyncio.run(verify_upgrade())
