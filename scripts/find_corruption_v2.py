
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
            
            # Count ALL votes
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='votes'")
            if cursor.fetchone():
                cursor.execute("SELECT COUNT(*) FROM votes")
                all_votes = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM votes WHERE entry_price <= 0")
                zeros = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM votes WHERE direction != 'WAIT'")
                non_wait = cursor.fetchone()[0]
                print(f"📊 {f}: Total Votes={all_votes}, Zeros={zeros}, Non-Wait={non_wait}")
                
                # Sample 1 record
                cursor.execute("SELECT * FROM votes LIMIT 1")
                print(f"   Sample: {cursor.fetchone()}")
            else:
                print(f"📊 {f}: No votes table.")
            conn.close()
        except Exception as e:
            print(f"❌ Error checking {f}: {e}")
    else:
        print(f"❓ {f} not found.")
