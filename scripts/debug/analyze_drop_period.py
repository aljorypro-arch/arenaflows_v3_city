
import sqlite3
import pandas as pd
import os

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def analyze_drop_period():
    if not os.path.exists(db_path):
        return

    try:
        conn = sqlite3.connect(db_path)
        
        # البحث في الجلسات التي تزامنت مع بداية الهبوط (مثلاً بين 2 صباحاً و 5 صباحاً اليوم)
        query = """
        SELECT s.id, s.timestamp, s.symbol, s.final_action, s.final_score
        FROM sessions s
        WHERE timestamp BETWEEN '2026-02-10T01:00:00' AND '2026-02-10T05:00:00'
        ORDER BY s.timestamp ASC
        """
        
        df = pd.read_sql_query(query, conn)
        
        print(f"\n{'='*80}")
        print(f"📉 ANALYSIS OF THE DROP PERIOD (01:00 AM - 05:00 AM)")
        print(f"{'='*80}\n")
        
        for _, session in df.iterrows():
            # جلب تفاصيل التصويت لكل جلسة لمعرفة ما إذا كان أحد القضاة يريد الـ SELL
            v_query = "SELECT judge_name, direction, confidence, reason FROM votes WHERE session_id = ?"
            v_df = pd.read_sql_query(v_query, conn, params=(session['id'],))
            
            # عرض فقط الجلسات التي كان فيها أي تصويت SELL أو BUY
            if not v_df[v_df['direction'] != 'WAIT'].empty:
                print(f"🆔 {session['id']} | 📅 {session['timestamp']} | 🏁 {session['final_action']} ({session['final_score']:.2f})")
                for _, v in v_df.iterrows():
                    if v['direction'] != 'WAIT':
                        print(f"   👉 [{v['judge_name']:<20}] -> {v['direction']:<5} ({v['confidence']}%) | Reason: {v['reason']}")
                print("-" * 50)
            
        conn.close()

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    analyze_drop_period()
