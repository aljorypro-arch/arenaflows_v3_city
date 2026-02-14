import sqlite3
import pandas as pd

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_flashback\audit_bull_run_canvas.db"
conn = sqlite3.connect(db_path)

# Query sessions where a SELL was issued
sell_sessions = pd.read_sql_query("""
SELECT s.id, s.timestamp, s.final_action, v.judge_name, v.direction, v.confidence, v.reason 
FROM sessions s
JOIN votes v ON s.id = v.session_id
WHERE s.final_action = 'SELL' 
AND v.judge_name = 'Judge_OS'
ORDER BY s.timestamp ASC
""", conn)

if not sell_sessions.empty:
    print("SELL Sessions for Judge_OS:")
    print(sell_sessions.tail(10).to_string())
else:
    print("No SELL sessions found for Judge_OS.")

conn.close()
