
import sqlite3
import pandas as pd
import os

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def analyze_honesty():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        
        # 1. جلب الجلسات التي شهدت انقساماً (أحدهم قال BUY/SELL والنتيجة كانت WAIT)
        query = """
        SELECT s.id, s.timestamp, s.symbol, s.final_action, s.final_score,
               (SELECT COUNT(*) FROM votes WHERE session_id = s.id AND direction = 'BUY') as buy_votes,
               (SELECT COUNT(*) FROM votes WHERE session_id = s.id AND direction = 'SELL') as sell_votes,
               (SELECT COUNT(*) FROM votes WHERE session_id = s.id) as total_judges
        FROM sessions s
        WHERE (buy_votes > 0 OR sell_votes > 0) AND final_action = 'WAIT'
        ORDER BY s.timestamp DESC
        LIMIT 20
        """
        
        df = pd.read_sql_query(query, conn)
        
        print(f"\n{'='*80}")
        print(f"⚖️ HONESTY REPORT: WHY DID WE MISS THESE {len(df)} OPPORTUNITIES?")
        print(f"{'='*80}\n")
        
        for _, session in df.iterrows():
            print(f"🆔 Session: {session['id']} | 📅 Time: {session['timestamp']}")
            print(f"🎯 Symbol: {session['symbol']} | 🏁 Final: {session['final_action']} (Score: {session['final_score']:.2f})")
            print(f"🗳️ Vote Count: BUY[{session['buy_votes']}] SELL[{session['sell_votes']}] Total Judges: {session['total_judges']}")
            
            # جلب تفاصيل التصويت لهذه الجلسة
            # استخدام ? لتفادي مشاكل الـ String IDs
            v_query = "SELECT judge_name, direction, confidence, reason FROM votes WHERE session_id = ?"
            v_df = pd.read_sql_query(v_query, conn, params=(session['id'],))
            
            print("   --- Individual Judges ---")
            for _, v in v_df.iterrows():
                marker = "🔥" if v['direction'] != 'WAIT' else "🛡️"
                print(f"   {marker} [{v['judge_name']:<20}] -> {v['direction']:<5} ({v['confidence']:>3}%) | Reason: {v['reason']}")
            
            print("-" * 80)
            
        conn.close()

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    analyze_honesty()
