
import sqlite3
import os

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\council_court.db"

def check_sessions():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print(f"🏛️ Inspecting Sessions: {db_path}")
        
        # We look for the most recent decisions to verify confidence scores
        cursor.execute("SELECT id, timestamp, final_action, final_score FROM sessions ORDER BY timestamp DESC LIMIT 10")
        rows = cursor.fetchall()
        for r in rows:
            print(f"ID: {r[0]} | TS: {r[1]} | Action: {r[2]} | Score: {r[3]}")
            
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_sessions()
