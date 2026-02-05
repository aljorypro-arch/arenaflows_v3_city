import sqlite3
import pandas as pd
from datetime import datetime

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\court_temp.db"

def quick_audit():
    try:
        # Open in read-only mode to avoid locking issues
        conn = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
        
        # Get Session Count
        sessions = pd.read_sql_query("SELECT COUNT(*) as count FROM sessions", conn)
        print(f"🏛️ Total Sessions: {sessions['count'][0]}")
        
        # Get Action Distribution
        actions = pd.read_sql_query("SELECT final_action, COUNT(*) as count FROM sessions GROUP BY final_action", conn)
        print("\n⚖️ Action Distribution:")
        print(actions)
        
        # Get Latest Votes
        latest_votes = pd.read_sql_query("SELECT judge_name, direction, confidence, reason FROM votes ORDER BY id DESC LIMIT 20", conn)
        print("\n🗳️ Latest Votes (Top 20):")
        print(latest_votes)
        
        conn.close()
    except Exception as e:
        print(f"❌ Error during quick audit: {e}")

if __name__ == "__main__":
    quick_audit()
