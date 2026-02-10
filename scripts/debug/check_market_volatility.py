
import sqlite3
import pandas as pd
import os

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def check_volatility():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    try:
        conn = sqlite3.connect(db_path)
        
        # جلب البيانات من جدول votes
        # نفترض أن entry_price هو السعر المسجل عند كل جلسة تصويت
        query = "SELECT timestamp, entry_price FROM votes WHERE entry_price > 0 ORDER BY timestamp ASC"
        df = pd.read_sql_query(query, conn)
        conn.close()

        if df.empty:
            print("📜 No price records found in database.")
            return

        # تحليل البيانات
        start_price = df.iloc[0]['entry_price']
        last_price = df.iloc[-1]['entry_price']
        max_price = df['entry_price'].max()
        min_price = df['entry_price'].min()
        
        start_time = df.iloc[0]['timestamp']
        last_time = df.iloc[-1]['timestamp']

        # حساب التغيرات المئوية
        total_change = ((last_price - start_price) / start_price) * 100
        max_swing = ((max_price - min_price) / min_price) * 100
        change_from_low = ((last_price - min_price) / min_price) * 100
        change_from_high = ((last_price - max_price) / max_price) * 100

        print(f"\n{'='*60}")
        print(f"📊 MARKET VOLATILITY ANALYSIS (Live DB)")
        print(f"{'='*60}")
        print(f"📅 Period: {start_time} to {last_time}")
        print(f"🏁 Start Price: {start_price:,.2f}")
        print(f"📈 Max Price:   {max_price:,.2f}")
        print(f"📉 Min Price:   {min_price:,.2f}")
        print(f"🏁 Last Price:  {last_price:,.2f}")
        print(f"{'-'*60}")
        print(f"🔄 Total Change (Start -> Last): {total_change:+.2f}%")
        print(f"⚡ Max Swing (Min -> Max):       {max_swing:+.2f}%")
        print(f"{'='*60}\n")
        
        if abs(total_change) > 2.0 or max_swing > 2.0:
            print(f"✅ YES: Market moved more than 2% during this period.")
        else:
            print(f"❌ NO: Market stayed within a 2% range.")

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_volatility()
