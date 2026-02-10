
import sqlite3
import pandas as pd
import os

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def inspect_last_sessions():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        
        print("\n--- Last 5 Court Sessions ---")
        query_sessions = "SELECT * FROM sessions ORDER BY timestamp DESC LIMIT 5"
        df_sessions = pd.read_sql_query(query_sessions, conn)
        print(df_sessions)
        
        print("\n--- Votes for these Sessions ---")
        session_ids = df_sessions['id'].tolist()
        if session_ids:
            query_votes = f"SELECT * FROM votes WHERE session_id IN ({','.join(['?']*len(session_ids))}) ORDER BY session_id, judge_name"
            df_votes = pd.read_sql_query(query_votes, conn, params=session_ids)
            print(df_votes[['session_id', 'judge_name', 'direction', 'confidence', 'reason']])
        
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    inspect_last_sessions()
