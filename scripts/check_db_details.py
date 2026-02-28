
import sqlite3
import os

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

conn = sqlite3.connect(db_path)
c = conn.cursor()
c.execute("SELECT DISTINCT judge_name FROM votes")
print("Judge names:", [r[0] for r in c.fetchall()])
c.execute("SELECT DISTINCT direction FROM votes")
print("Directions:", [r[0] for r in c.fetchall()])
c.execute("SELECT judge_name, direction, count(*) FROM votes GROUP BY judge_name, direction")
for r in c.fetchall():
    print(f"Stats: {r}")
conn.close()
