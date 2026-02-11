import sqlite3

db_path = 'data/court_flashback/audit_corona_turbo.db'
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT consensus_details FROM sessions WHERE final_action != 'WAIT' LIMIT 5")
rows = cur.fetchall()
if not rows:
    # If all were WAIT, check any row
    cur.execute("SELECT consensus_details FROM sessions LIMIT 5")
    rows = cur.fetchall()

for i, row in enumerate(rows):
    print(f"Row {i}: {row[0]}")
conn.close()
