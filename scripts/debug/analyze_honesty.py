
import sqlite3
import pandas as pd
import os

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def analyze_missed_opportunities():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        
        # 1. جلب ملخص الجلسات
        # نبحث عن الجلسات التي كان فيها أي تصويت للدخول ولكن القرار النهائي كان WAIT
        query = """
        SELECT s.id, s.timestamp, s.symbol, s.final_action, s.final_score,
               COUNT(v.id) as total_judges,
               SUM(CASE WHEN v.direction = 'BUY' THEN 1 ELSE 0 END) as buy_votes,
               SUM(CASE WHEN v.direction = 'SELL' THEN 1 ELSE 0 END) as sell_votes,
               MAX(v.entry_price) as ref_price
        FROM sessions s
        JOIN votes v ON s.id = v.session_id
        GROUP BY s.id
        HAVING (buy_votes > 0 OR sell_votes > 0) AND final_action = 'WAIT'
        ORDER BY s.timestamp DESC
        """
        
        missed_df = pd.read_sql_query(query, conn)
        
        print(f"\n{'='*70}")
        print(f"🕵️‍♂️ HONESTY INVESTIGATION: MISSED OPPORTUNITIES")
        print(f"{'='*70}")
        
        if missed_df.empty:
            print("📜 No 'Split Decision' sessions found where entry was suggested.")
        else:
            print(f"⚠️ Found {len(missed_df)} sessions where some judges suggested entry but were overruled.")
            print("-" * 70)
            # عرض آخر 10 حالات
            for _, row in missed_df.head(10).iterrows():
                print(f"📅 Time: {row['timestamp']} | Symbol: {row['symbol']}")
                print(f"⚖️ Votes: BUY[{row['buy_votes']}] SELL[{row['sell_votes']}] out of {row['total_judges']} judges")
                print(f"🏁 Final Decision: {row['final_action']} (Score: {row['final_score']})")
                
                # جلب تفاصيل القضاة لهذه الجلسة
                v_query = f"SELECT judge_name, direction, confidence, reason FROM votes WHERE session_id = {row['id']}"
                v_df = pd.read_sql_query(v_query, conn)
                for _, v in v_df.iterrows():
                    if v['direction'] != 'WAIT':
                        print(f"   👉 [{v['judge_name']}] suggested {v['direction']} ({v['confidence']}%) - Reason: {v['reason']}")
                print("-" * 50)

        # 2. تحليل حركة السعر بعد الفرص الضائعة (إذا أمكن)
        # هذا يتطلب مقارنة السعر في الجلسة المسجلة مع السعر الحالي أو آخر سعر مسجل
        
        conn.close()

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    analyze_missed_opportunities()
