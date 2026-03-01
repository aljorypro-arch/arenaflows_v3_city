import os
import sqlite3
import pandas as pd
from typing import Dict

def run_forensic(context: dict) -> dict:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    
    if 'mode' not in context or not context['mode']:
        mode = "FULL_RECONSTRUCTION"
    else:
        mode = context['mode']
    
    db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\council_court.db"

    def extract_dialogue():
        if not os.path.exists(db_path):
            print("❌ Database not found.")
            return

        try:
            conn = sqlite3.connect(db_path)
            
            # Check sessions
            print("\n--- Latest 5 Sessions (council_court.db) ---")
            query_sessions = "SELECT * FROM sessions ORDER BY timestamp DESC LIMIT 5"
            df_sessions = pd.read_sql_query(query_sessions, conn)
            print(df_sessions)
            
            # Check votes reasoning
            print("\n--- Internal Dialogue (Judge Reasoning) ---")
            session_ids = df_sessions['id'].tolist()
            if session_ids:
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='votes'")
                if cursor.fetchone():
                    query_votes = f"SELECT session_id, judge_name, direction, confidence, reason FROM votes WHERE session_id IN ({','.join(['?']*len(session_ids))}) ORDER BY session_id DESC"
                    df_votes = pd.read_sql_query(query_votes, conn, params=session_ids)
                    for sid in session_ids:
                        print(f"\n🔹 Session: {sid}")
                        sub = df_votes[df_votes['session_id'] == sid]
                        for _, row in sub.iterrows():
                            print(f"  [{row['judge_name']}] ({row['direction']}@{row['confidence']}%): {row['reason']}")
                else:
                    print("⚠️ Table 'votes' not found in council_court.db")
            
            conn.close()
        except Exception as e:
            print(f"❌ Error: {e}")

    if mode == "FULL_RECONSTRUCTION":
        extract_dialogue()

    return {"status": "completed", "mode": mode}