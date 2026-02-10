
import sqlite3
import os

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def inspect_db():
    if not os.path.exists(db_path):
        print(f"❌ Database not found at {db_path}")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get table list
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"Tables: {tables}")
        
        for table in tables:
            name = table[0]
            print(f"\n--- Schema for {name} ---")
            cursor.execute(f"PRAGMA table_info({name})")
            columns = cursor.fetchall()
            for col in columns:
                print(col)
            
            print(f"\n--- Last 5 entries for {name} ---")
            cursor.execute(f"SELECT * FROM {name} ORDER BY id DESC LIMIT 5")
            rows = cursor.fetchall()
            for row in rows:
                print(row)
                
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    inspect_db()
