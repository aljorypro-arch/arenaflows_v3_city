
import sqlite3
import pandas as pd
import os

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def check_db_schema():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("PRAGMA table_info(votes)")
        print("\n--- Votes Table Schema ---")
        for col in cursor.fetchall():
            print(col)
            
        cursor.execute("PRAGMA table_info(sessions)")
        print("\n--- Sessions Table Schema ---")
        for col in cursor.fetchall():
            print(col)
            
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_db_schema()
