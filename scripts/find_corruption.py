
import sqlite3
import os

files = ["sovereign_court.db", "council_court.db", "court_temp.db"]
base_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live"

for f in files:
    path = os.path.join(base_path, f)
    if os.path.exists(path):
        try:
            conn = sqlite3.connect(path)
            cursor = conn.cursor()
            
            # Check if votes table exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='votes'")
            if cursor.fetchone():
                cursor.execute("SELECT COUNT(*) FROM votes WHERE entry_price <= 0 AND direction != 'WAIT'")
                count = cursor.fetchone()[0]
                print(f"📊 {f}: Found {count} records with entry_price <= 0")
            else:
                # Sessions table maybe?
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sessions'")
                if cursor.fetchone():
                    print(f"📊 {f}: Has sessions but no votes table.")
                else:
                    print(f"📊 {f}: Table structure unknown.")
            conn.close()
        except Exception as e:
            print(f"❌ Error checking {f}: {e}")
    else:
        print(f"❓ {f} not found.")
