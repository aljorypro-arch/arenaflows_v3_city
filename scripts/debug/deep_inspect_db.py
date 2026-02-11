import sqlite3
import pandas as pd

db_path = 'data/court_flashback/audit_bull_run_visual.db'

def deep_inspect_db():
    conn = sqlite3.connect(db_path)
    
    print("\n🏛️ DEEP INSPECTION OF JUDICIAL RECORDS:")
    
    # 1. Total records check
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM sessions')
    total = cursor.fetchone()[0]
    print(f"Total sessions in DB: {total}")
    
    # 2. Distinct final actions
    cursor.execute('SELECT DISTINCT final_action FROM sessions')
    actions = cursor.fetchall()
    print(f"Distinct final actions: {actions}")
    
    # 3. Check for ANY non-WAIT actions
    query = "SELECT timestamp, final_action, final_score FROM sessions WHERE final_action NOT LIKE '%WAIT%'"
    df = pd.read_sql_query(query, conn)
    
    if not df.empty:
        print(f"\n✅ FOUND {len(df)} NON-WAIT ACTIONS:")
        print(df)
    else:
        print("\n❌ No non-WAIT actions found in the 'final_action' column.")
        
        # Check first 5 rows to see what's actually there
        print("\nSample of first 5 rows:")
        cursor.execute('SELECT * FROM sessions LIMIT 5')
        print(cursor.fetchall())
        
    conn.close()

if __name__ == "__main__":
    deep_inspect_db()
