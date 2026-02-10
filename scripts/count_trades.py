
import sqlite3
import pandas as pd
import os

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def count_trades():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        
        # Count sessions by action
        query_sessions = "SELECT final_action, COUNT(*) as count FROM sessions GROUP BY final_action"
        df_sessions = pd.read_sql_query(query_sessions, conn)
        print("\n--- Sessions Summary ---")
        print(df_sessions)
        
        # Get count of non-WAIT actions
        total_trades = df_sessions[df_sessions['final_action'].isin(['BUY', 'SELL', 'LONG', 'SHORT', 'EXIT'])]['count'].sum()
        print(f"\n🚀 Total Trading Decisions (Historical): {total_trades}")
        
        # Check current status from monitor.json logic
        # But we already saw it was empty.
        
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    count_trades()
