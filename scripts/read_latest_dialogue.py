
import sqlite3
import os

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def read_latest():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, timestamp FROM sessions ORDER BY timestamp DESC LIMIT 1")
        row = cursor.fetchone()
        if not row:
            print("❌ No sessions found.")
            return
            
        sid, ts = row
        print(f"\n🏛️ SESSION: {sid} | TIMESTAMP: {ts}")
        
        cursor.execute("SELECT judge_name, direction, confidence, reason FROM votes WHERE session_id = ?", (sid,))
        votes = cursor.fetchall()
        
        print("\n--- JUDGE DIALOGUE ---")
        for vn, dr, cf, rs in votes:
            print(f"🔹 [{vn}]")
            print(f"   Action: {dr}@{cf}%")
            print(f"   Reasoning: {rs}")
            print("-" * 30)
            
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    read_latest()
