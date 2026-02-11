import sqlite3
import os

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

if not os.path.exists(db_path):
    print(f"Error: Database file not found at {db_path}")
else:
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if sessions table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sessions'")
        if not cursor.fetchone():
            print("Error: Table 'sessions' not found in the database.")
        else:
            cursor.execute("SELECT MIN(timestamp) FROM sessions")
            first_date = cursor.fetchone()[0]
            print(f"FIRST_DATE:{first_date}")
            
        conn.close()
    except Exception as e:
        print(f"An error occurred: {e}")
