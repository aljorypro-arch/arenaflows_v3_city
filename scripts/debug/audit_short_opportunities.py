import sqlite3
import os

db_path = r'D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# استعلام عن آخر الجلسات وأصوات القضاة
query = '''
SELECT s.timestamp, s.final_action, v.judge_name, v.direction, v.confidence, v.reason 
FROM sessions s 
JOIN votes v ON s.id = v.session_id 
WHERE s.id >= 'CASE-20260210-0117' 
ORDER BY s.timestamp ASC
'''

cursor.execute(query)
rows = cursor.fetchall()
for row in rows:
    print(row)

conn.close()
