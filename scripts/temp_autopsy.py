import sqlite3
import pandas as pd
import os

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_flashback\audit_bull_run_canvas.db"
if not os.path.exists(db_path):
    print(f"DB not found: {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
query = """
SELECT s.timestamp, s.symbol, s.final_action, s.final_score, v.justification 
FROM sessions s
JOIN votes v ON s.id = v.session_id
WHERE s.final_action != 'WAIT'
ORDER BY s.timestamp ASC
"""
df = pd.read_sql_query(query, conn)
conn.close()

print("SOVEREIGN POST-MORTEM: V4 FIGHTER TRADE ANALYSIS")
print("="*80)
for i, row in df.iterrows():
    print(f"[{row['timestamp']}] ACTION: {row['final_action']} | SCORE: {row['final_score']}")
    print(f"   REASON: {row['justification']}")
    print("-" * 40)
