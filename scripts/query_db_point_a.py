import sqlite3
import pandas as pd

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_flashback\audit_bull_run_canvas.db"
conn = sqlite3.connect(db_path)

# Query sessions where a BUY order was issued
buy_sessions = pd.read_sql_query("SELECT id, timestamp, final_action FROM sessions WHERE final_action = 'BUY'", conn)
print("BUY Sessions:")
print(buy_sessions)

if not buy_sessions.empty:
    session_id = buy_sessions.iloc[0]['id']
    print(f"\n--- Investigating Session: {session_id} ---")
    votes = pd.read_sql_query(f"SELECT judge_name, direction, confidence, reason FROM votes WHERE session_id = '{session_id}'", conn)
    print(votes.to_string())

conn.close()
