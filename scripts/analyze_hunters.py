import sqlite3
import re
from collections import Counter

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court\judicial_memory.db"

def analyze_hunters():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # محاولة جلب البيانات مباشرة من العمود الجديد أولاً
    try:
        cursor.execute("SELECT hunter FROM cases WHERE hunter IS NOT NULL AND hunter != ''")
        hunters_from_col = [row[0] for row in cursor.fetchall()]
    except:
        hunters_from_col = []
        
    # جلب أسماء القضاة من الـ case_id للحالات القديمة
    cursor.execute("SELECT case_id FROM cases")
    case_ids = [row[0] for row in cursor.fetchall()]
    
    conn.close()
    
    extraction_counter = Counter()
    
    for cid in case_ids:
        # التنسيق المتوقع: CASE-YYYY-MM-DDTHH:MM:SS-HUNTER-COUNTER
        parts = cid.split('-')
        if len(parts) >= 5:
            # الصياد هو الجزء قبل الأخير
            hunter = parts[-2]
            extraction_counter[hunter] += 1
        else:
            extraction_counter["UNKNOWN FORMAT"] += 1
            
    return extraction_counter

if __name__ == "__main__":
    results = analyze_hunters()
    print("--- 📊 إحصائيات الصيادين (Hunter Statistics) ---")
    total = sum(results.values())
    sorted_results = sorted(results.items(), key=lambda x: x[1], reverse=True)
    
    for hunter, count in sorted_results:
        percentage = (count / total) * 100
        print(f"🏹 {hunter:20}: {count:5} نية ({percentage:5.2f}%)")
    
    print("-" * 40)
    print(f"📈 المجموع الكلي: {total} نية قضائية.")
