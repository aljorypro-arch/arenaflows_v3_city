
import sqlite3
import os

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def inspect_prices():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, entry_price FROM votes LIMIT 20")
        rows = cursor.fetchall()
        print("\n--- First 20 IDs and Prices ---")
        for r in rows:
            print(r)
            
        cursor.execute("SELECT COUNT(*) FROM votes WHERE entry_price > 0")
        positives = cursor.fetchone()[0]
        print(f"\n📊 Positive Prices (>0): {positives}")
        
        cursor.execute("SELECT COUNT(*) FROM votes WHERE entry_price IS NULL")
        nulls = cursor.fetchone()[0]
        print(f"📊 NULL Prices: {nulls}")
        
        cursor.execute("SELECT COUNT(*) FROM votes WHERE entry_price = 0")
        exact_zeros = cursor.fetchone()[0]
        print(f"📊 Exact Zero Prices (0.0): {exact_zeros}")
        
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    inspect_prices()
