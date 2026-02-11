import sqlite3
import pandas as pd
import json

db_path = 'data/court_flashback/audit_bull_run_visual.db'

def dissect_missed_opportunity():
    conn = sqlite3.connect(db_path)
    
    # نأخذ عينة من منتصف الصعود (حيث كان السعر يرتفع بقوة)
    query = """
    SELECT s.timestamp, s.final_action, v.judge_name, v.direction, v.confidence, v.reason
    FROM sessions s
    JOIN votes v ON s.id = v.session_id
    WHERE s.timestamp BETWEEN '2026-02-06T10:00:00' AND '2026-02-06T20:00:00'
    ORDER BY s.timestamp ASC
    """
    df = pd.read_sql_query(query, conn)
    
    print("\n⚖️ DISSECTION OF THE BULL RUN ASCENT (Feb 06, 10:00 - 20:00)")
    print("="*80)
    
    if df.empty:
        print("❌ No detailed data found for this specific window.")
        conn.close()
        return

    # Group by timestamp to see the council session
    sessions = df.groupby('timestamp')
    
    for ts, group in list(sessions)[:10]: # Print first 10 sessions in that window
        print(f"\n🕒 Time: {ts}")
        print(f"🏛️ Final Decision: {group['final_action'].iloc[0]}")
        for _, row in group.iterrows():
            icon = "🟢" if row['direction'] == "BUY" else "⚪"
            print(f"   {icon} {row['judge_name']}: {row['direction']} ({row['confidence']:.1f}%) -> {row['reason']}")
            
    conn.close()

if __name__ == "__main__":
    dissect_missed_opportunity()
