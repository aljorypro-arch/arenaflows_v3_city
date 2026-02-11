import sqlite3

db_path = 'data/court_flashback/audit_corona_turbo.db'
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT DISTINCT judge_name FROM votes")
rows = cur.fetchall()
print("Judges found in DB:")
for r in rows:
    print(f"- {r[0]}")
conn.close()
