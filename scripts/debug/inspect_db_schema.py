import sqlite3

db_path = 'data/court_flashback/audit_corona_turbo.db'
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("PRAGMA table_info(sessions)")
columns = cur.fetchall()
for col in columns:
    print(col)
conn.close()
