
import sqlite3
import os

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

if not os.path.exists(db_path):
    print(f"File not found: {db_path}")
else:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT count(*) FROM sessions")
    print(f"Sessions count: {c.fetchone()[0]}")
    c.execute("SELECT count(*) FROM votes")
    print(f"Votes count: {c.fetchone()[0]}")
    conn.close()
