import sqlite3
import json

db_path = 'data/court_flashback/audit_corona_turbo.db'
conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Get the last 10 votes of Sovereign Fusion to see if it recovered from "Insufficient Data"
cur.execute("""
    SELECT reason, confidence, timestamp 
    FROM votes 
    WHERE judge_name = 'Judge_Sovereign_Fusion' 
    ORDER BY timestamp DESC 
    LIMIT 20
""")

rows = cur.fetchall()
print("Sovereign Fusion Latest Justifications:")
for r in rows:
    print(f"[{r[2]}] Conf: {r[1]}% | Reason: {r[0]}")

conn.close()
