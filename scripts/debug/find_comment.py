import sqlite3
import os

db_path = r'D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db'

def find_by_session(session_id):
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    query = '''
    SELECT v.id, s.timestamp, v.judge_name, v.direction, v.reason 
    FROM sessions s 
    JOIN votes v ON s.id = v.session_id 
    WHERE s.id = ?
    ORDER BY v.id ASC
    '''
    cursor.execute(query, (session_id,))
    
    results = cursor.fetchall()
    conn.close()
    
    if not results:
        print(f"No results found for Session: {session_id}")
    else:
        for r in results:
            print(f"ID: {r[0]} | Timestamp: {r[1]} | Judge: {r[2]} | Verdict: {r[3]} | Comment: {r[4]}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "--session":
        find_by_session(sys.argv[2])
    else:
        term = sys.argv[1] if len(sys.argv) > 1 else "Wave 5 Complete"
        find_by_session(term)
