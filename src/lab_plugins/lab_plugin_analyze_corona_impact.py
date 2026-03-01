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
    
    db_path = os.path.join(project_root, 'data/court_flashback/audit_corona_turbo.db')
    
    def connect_to_database(db_path: str) -> pd.DataFrame:
        conn = sqlite3.connect(db_path)
        query = """
        SELECT judge_name, direction, confidence, reason, timestamp 
        FROM votes
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    
    def analyze_judges_impact(df: pd.DataFrame) -> Dict[str, Dict]:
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
            
            if row['reason'] and len(impact_stats[jid]['reasons']) < 10:
                impact_stats[jid]['reasons'].append(row['reason'])
        
        return impact_stats
    
    def print_analysis_summary(impact_stats: Dict[str, Dict]):
        for jid, stats in impact_stats.items():
            avg_conf = (stats['total_conf'] / stats['count']) if stats['count'] > 0 else 0
            wait_pct = (stats['WAIT'] / stats['count']) * 100 if stats['count'] > 0 else 0
            
            print(f"👤 Judge: {jid}")
            print(f"   - Total Votes: {stats['count']}")
            print(f"   - Decisions Breakdown:")
            print(f"     ⚪ WAIT: {stats.get('WAIT', 0)} ({wait_pct:.1f}%)")
            print(f"     🟢 BUY:  {stats.get('BUY', 0)}")
            print(f"     🔴 SELL: {stats.get('SELL', 0)}")
            print(f"   - Avg Confidence: {avg_conf:.1f}%")
            
            unique_reasons = list(set(stats['reasons']))[:3]
            if unique_reasons:
                print(f"   - Key Justifications: {', '.join(unique_reasons)}")
            
            # Impact Assessment
            if jid == "Judge_Sovereign_Fusion":
                print("   - 🛡️ ROLE: The Guard (Detected market traps and structural crashes)")
            elif jid == "Judge_MarketMaker":
                print("   - 💧 ROLE: The Liquidity Watcher (Monitored order book chaos)")
            elif jid == "Judge_Trend":
                print("   - 📉 ROLE: The Trend Evaluator (Confirmed the macro downfall)")
            
            print("-" * 50)
    
    df = connect_to_database(db_path)
    impact_stats = analyze_judges_impact(df)
    print_analysis_summary(impact_stats)

    return {"analysis": "completed"}