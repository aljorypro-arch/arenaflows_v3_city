import os
import sqlite3
import pandas as pd
from typing import Dict

def run_forensic(context: dict) -> dict:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    
    # Add project root to sys.path for local imports
    if project_root not in sys.path:
        sys.path.append(project_root)
    
    db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_flashback\audit_bull_run_canvas.db"
    
    conn = sqlite3.connect(db_path)
    
    query = """
    SELECT s.id, s.timestamp, s.final_action, v.judge_name, v.direction, v.confidence, v.reason 
    FROM sessions s
    JOIN votes v ON s.id = v.session_id
    WHERE s.final_action = 'BUY' 
    AND v.judge_name = 'Judge_OS'
    ORDER BY s.timestamp ASC
    """
    
    df = pd.read_sql_query(query, conn)
    
    if not df.empty:
        print("Detected BUY Sessions for Judge_OS:")
        
        # Group by Reason to see the clusters of signals
        reason_counts = df['reason'].value_counts()
        print("\n--- Reason Distribution ---")
        print(reason_counts)
        
        print("\n--- Detailed Log (First 3 of each unique reason) ---")
        for reason in reason_counts.index:
            print(f"\nTarget Reason: {reason}")
            print(df[df['reason'] == reason].head(3).to_string())
    else:
        print("No BUY sessions found for Judge_OS.")
    
    conn.close()
    
    return {"analysis": "Completed", "mode": context.get('mode', 'FULL_RECONSTRUCTION')}