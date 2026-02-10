
import sqlite3
import os

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\council_court.db"

def deep_audit():
    if not os.path.exists(db_path):
        print("❌ Council Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print(f"🏛️ Deep Audit: {db_path}")
        
        cursor.execute("SELECT COUNT(*) FROM votes")
        total = cursor.fetchone()[0]
        print(f"📊 Total Records in 'votes': {total}")
        
        columns = ["verdict_id", "timestamp", "entry_price", "signature"]
        for col in columns:
            cursor.execute(f"SELECT COUNT(*) FROM votes WHERE {col} IS NULL")
            null_count = cursor.fetchone()[0]
            pct = (null_count / total) * 100 if total > 0 else 0
            print(f"❌ {col} is NULL in: {null_count} rows ({pct:.1f}%)")
            
        cursor.execute("SELECT COUNT(*) FROM votes WHERE timestamp IS NULL AND session_id IS NULL")
        ghost_records = cursor.fetchone()[0]
        print(f"👻 Ghost Records (No Timestamp/Session): {ghost_records}")
        
        cursor.execute("SELECT MIN(id), MAX(id) FROM votes WHERE timestamp IS NOT NULL")
        valid_range = cursor.fetchone()
        print(f"✅ Valid Data Range (ID): {valid_range}")

        conn.close()
    except Exception as e:
        print(f"❌ Audit Error: {e}")

if __name__ == "__main__":
    deep_audit()
