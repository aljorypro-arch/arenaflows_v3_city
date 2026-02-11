import sqlite3
import os

db_path = 'data/court_flashback/audit_corona_2020.db'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('SELECT count(*) FROM sessions')
    count = cur.fetchone()[0]
    print(f"Total Sessions Recorded: {count}")
    conn.close()
else:
    print("Database not found yet.")
