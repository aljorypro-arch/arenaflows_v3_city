import sqlite3
import pandas as pd
import json

db_path = 'data/court_flashback/audit_bull_run_visual.db'

def analyze_bull_impact():
    conn = sqlite3.connect(db_path)
    
    # query the votes table
    query = """
    SELECT judge_name, direction, confidence, reason, timestamp 
    FROM votes
    """
    df = pd.read_sql_query(query, conn)
    
    if df.empty:
        print("❌ No votes found in the database.")
        conn.close()
        return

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
            
    print("\n⚖️ JUDICIAL IMPACT ANALYSIS - BULL RUN AUDIT")
    print("="*60)
    
    for jid, stats in impact_stats.items():
        avg_conf = (stats['total_conf'] / stats['count']) if stats['count'] > 0 else 0
        
        print(f"👤 Judge: {jid}")
        print(f"   - Decisions: BUY: {stats.get('BUY', 0)}, SELL: {stats.get('SELL', 0)}, WAIT: {stats.get('WAIT', 0)}")
        print(f"   - Average Confidence: {avg_conf:.1f}%")
        
        unique_reasons = list(set(stats['reasons']))
        print(f"   - Sample Reasons: {unique_reasons[:3]}")
        print("-" * 50)
    
    conn.close()

if __name__ == "__main__":
    analyze_bull_impact()
