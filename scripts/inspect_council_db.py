
import sqlite3
import os

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\council_court.db"

def inspect_db():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print(f"🏛️ Inspecting: {db_path}")
        
        print("\n--- TABLE: votes SCHEMA ---")
        cursor.execute("PRAGMA table_info(votes)")
        for row in cursor.fetchall():
            print(row)
            
        print("\n--- LATEST 5 ROWS ---")
        cursor.execute("SELECT * FROM votes ORDER BY id DESC LIMIT 5")
        rows = cursor.fetchall()
        for r in rows:
            print(r)
            
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    inspect_db()
