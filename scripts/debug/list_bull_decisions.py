import sqlite3
import pandas as pd
import json

db_path = 'data/court_flashback/audit_bull_run_visual.db'

def list_all_decisions():
    conn = sqlite3.connect(db_path)
    
    # استخراج كل الجلسات التي لم تكن WAIT أو التي كانت WAIT ولكن بوجود Buy من أحد القضاة
    query = """
    SELECT s.timestamp, s.final_action, s.final_score, v.judge_name, v.direction, v.confidence, v.reason
    FROM sessions s
    JOIN votes v ON s.id = v.session_id
    ORDER BY s.timestamp ASC
    """
    df = pd.read_sql_query(query, conn)
    
    if df.empty:
        print("❌ No data found.")
        conn.close()
        return

    # حفظ النتائج في ملف JSON للمعاينة الدقيقة
    sessions = []
    for ts, group in df.groupby('timestamp'):
        session = {
            "timestamp": ts,
            "final_action": group['final_action'].iloc[0],
            "final_score": float(group['final_score'].iloc[0]),
            "votes": []
        }
        for _, row in group.iterrows():
            session["votes"].append({
                "judge": row['judge_name'],
                "decision": row['direction'],
                "confidence": float(row['confidence']),
                "reason": row['reason']
            })
        sessions.append(session)

    with open('data/debug_bull_decisions.json', 'w', encoding='utf-8') as f:
        json.dump(sessions, f, indent=4, ensure_ascii=False)
        
    print(f"✅ Extracted {len(sessions)} sessions to data/debug_bull_decisions.json")
    
    # طباعة عينة من اللحظات التي "كاد" فيها أن يدخل (ثقة قريبة من 70)
    print("\n⚖️ POTENTIAL OPPORTUNITIES (Confidence approaching 70%):")
    for s in sessions:
        if s['final_score'] > 0.6 and s['final_score'] < 0.7:
             print(f"🕒 {s['timestamp']} | Score: {s['final_score']*100:.1f}% | Action: {s['final_action']}")
             for v in s['votes']:
                 print(f"   - {v['judge']}: {v['decision']} ({v['confidence']*100:.1f}%) -> {v['reason']}")

    conn.close()

if __name__ == "__main__":
    list_all_decisions()
