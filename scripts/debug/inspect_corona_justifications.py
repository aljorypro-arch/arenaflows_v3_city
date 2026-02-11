import sqlite3
import pandas as pd

def inspect_corona_justifications():
    db_path = 'data/court_flashback/audit_corona_turbo.db'
    conn = sqlite3.connect(db_path)
    
    print("--- BUY DECISIONS SAMPLES ---")
    query = """
    SELECT s.timestamp, s.final_action, v.judge_name, v.direction, v.confidence, v.reason 
    FROM sessions s 
    JOIN votes v ON s.id = v.verdict_id 
    WHERE s.final_action = 'BUY' 
    AND s.timestamp >= '2020-03-12T00:00:00'
    LIMIT 15
    """


    df_buy = pd.read_sql_query(query, conn)
    print(df_buy)
    
    print("\n--- ANY SELL/EXIT DECISIONS? ---")
    query_sell = "SELECT COUNT(*) FROM sessions WHERE final_action IN ('SELL', 'EXIT')"
    cursor = conn.cursor()
    cursor.execute(query_sell)
    print(f"SELL/EXIT count: {cursor.fetchone()[0]}")
    
    conn.close()

if __name__ == "__main__":
    inspect_corona_justifications()
