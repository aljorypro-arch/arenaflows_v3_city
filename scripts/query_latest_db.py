import sqlite3
import pandas as pd

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_flashback\audit_bull_run_canvas.db"
conn = sqlite3.connect(db_path)

# Query the absolute latest sessions
latest_sessions = pd.read_sql_query("SELECT id, timestamp, symbol, final_action FROM sessions ORDER BY timestamp DESC LIMIT 20", conn)
print("Latest Sessions:")
print(latest_sessions)

if not latest_sessions.empty:
    for _, session in latest_sessions.iterrows():
        session_id = session['id']
        votes = pd.read_sql_query(f"SELECT judge_name, direction, confidence, reason FROM votes WHERE session_id = '{session_id}'", conn)
        if not votes.empty:
            print(f"\n--- Session: {session_id} ({session['timestamp']}) ---")
            print(votes.to_string())

conn.close()
