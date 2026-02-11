import sqlite3
import pandas as pd

db_path = 'data/court_flashback/audit_bull_run_visual.db'

def check_new_results():
    conn = sqlite3.connect(db_path)
    
    # Check total decisions made that are NOT WAIT
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM sessions WHERE final_action != "WAIT"')
    trades = cursor.fetchone()[0]
    
    # Get details of those decisions
    query = """
    SELECT timestamp, final_action, final_score 
    FROM sessions 
    WHERE final_action != "WAIT"
    ORDER BY timestamp ASC
    """
    df = pd.read_sql_query(query, conn)
    
    print(f"\n📊 NEW AUDIT RESULTS (Threshold: 68%):")
    print(f"Total Trades Executed: {trades}")
    print("-" * 40)
    
    if trades > 0:
        print(df.to_string(index=False))
    else:
        print("⚪ Still no trades executed. The system is still very cautious.")
        
    conn.close()

if __name__ == "__main__":
    check_new_results()
