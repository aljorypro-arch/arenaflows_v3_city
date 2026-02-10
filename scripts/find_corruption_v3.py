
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
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='votes'")
            if cursor.fetchone():
                cursor.execute("SELECT COUNT(*) FROM votes WHERE (entry_price <= 0 OR entry_price IS NULL) AND direction != 'WAIT'")
                count = cursor.fetchone()[0]
                print(f"📊 {f}: Found {count} records with entry_price <= 0 OR NULL (Non-WAIT)")
            conn.close()
        except Exception as e:
            print(f"❌ Error checking {f}: {e}")
