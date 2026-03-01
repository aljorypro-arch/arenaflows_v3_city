import os
import sqlite3
import pandas as pd
from typing import Dict, List

def run_forensic(context: dict) -> dict:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    
    if 'mode' not in context or context['mode'] == '':
        mode = 'FULL_RECONSTRUCTION'
    else:
        mode = context['mode']
    
    db_path = os.path.join(project_root, 'data/court_flashback/audit_bull_run_visual.db')
    
    def connect_db(db_path: str) -> pd.DataFrame:
        conn = sqlite3.connect(db_path)
        query = """
        SELECT judge_name, direction, confidence, reason, timestamp 
        FROM votes
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    
    def analyze_votes(df: pd.DataFrame) -> Dict[str, Dict]:
        if df.empty:
            print("❌ No votes found in the database.")
            return {}
        
        impact_stats = {}
        
        for _, row in df.iterrows():
            jid = row['judge_name']
            decision = row['direction']
            confidence = row['confidence']
            
            if jid not in impact_stats:
                impact_stats[jid] = {'WAIT': 0, 'BUY': 0, 'SELL': 0, 'total_conf': 0, 'count': 0, 'reasons': []}
            
            impact_stats[jid][decision] = impact_stats[jid].get(decision, 0) + 1
            impact_stats[jid]['total_conf'] += confidence
            impact_stats[jid]['count'] += 1
            
            if row['reason']:
                impact_stats[jid]['reasons'].append(row['reason'])
        
        for jid, stats in impact_stats.items():
            avg_conf = (stats['total_conf'] / stats['count']) if stats['count'] > 0 else 0
            print(f"👤 Judge: {jid}")
            print(f"   - Decisions: BUY: {stats.get('BUY', 0)}, SELL: {stats.get('SELL', 0)}, WAIT: {stats.get('WAIT', 0)}")
            print(f"   - Average Confidence: {avg_conf:.1f}%")
            unique_reasons = list(set(stats['reasons']))
            print(f"   - Sample Reasons: {unique_reasons[:3]}")
            print("-" * 50)
        
        return impact_stats
    
    df = connect_db(db_path)
    
    if mode == 'FULL_RECONSTRUCTION':
        result = analyze_votes(df)
    else:
        raise ValueError("Unknown mode provided.")
    
    return result