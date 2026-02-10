
import sqlite3
import os

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def find_crime():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print(f"🏛️ Investigating Crime Scene: {db_path}")
        
        # Conan query
        cursor.execute("SELECT * FROM votes WHERE entry_price <= 0 AND direction != 'WAIT' ORDER BY id DESC")
        rows = cursor.fetchall()
        
        if rows:
            print(f"🚨 Found {len(rows)} Criminal Records (Zero Price + Active Signal):")
            for r in rows:
                print(r)
        else:
            print("✅ No zero-price active signals found in sovereign_court.db.")
            
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    find_crime()
