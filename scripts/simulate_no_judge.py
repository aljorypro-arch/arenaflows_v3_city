import sqlite3
import json

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court\judicial_memory.db"

def simulate_unfiltered_intents():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # نجلب جميع القضايا التي تم تقييمها (is_correct) لنرى النتيجة الحقيقية
    cursor.execute("SELECT case_id, hunter, verdict_action, outcome_trend, entry_price, final_price, full_payload FROM cases")
    rows = cursor.fetchall()
    conn.close()
    
    total_intents = len(rows)
    winning_intents = 0
    losing_intents = 0
    neutral_intents = 0
    
    # سنحاكي ما لو نفذت "النية الأولى للصياد" بدلاً من قرار المحكمة "WAIT"
    for row in rows:
        case_id, hunter, verdict, actual_trend, entry, final, payload_str = row
        
        try:
            payload = json.loads(payload_str)
            testimonies = payload.get("testimonies", [])
            if not testimonies: continue
            
            # نية الصياد هي دائماً أول شهادة
            hunter_intent = testimonies[0].get("action")
            
            if hunter_intent in ["WAIT", "HOLD", "NEUTRAL"]:
                neutral_intents += 1
                continue
                
            # إذا كانت نية الصياد مطابقة للواقع اللاحق (actual_trend)
            if hunter_intent == actual_trend:
                winning_intents += 1
            else:
                losing_intents += 1
                
        except:
            continue
            
    return total_intents, winning_intents, losing_intents, neutral_intents

if __name__ == "__main__":
    total, win, loss, neut = simulate_unfiltered_intents()
    active_intents = win + loss
    win_rate = (win / active_intents * 100) if active_intents > 0 else 0
    
    print(f"--- 🧪 محاكاة 'المدينة بلا قضاء' (Simulation) ---")
    print(f"📈 مجموع النوايا المحللة: {total}")
    print(f"💤 نوايا سلبية (WAIT/HOLD): {neut}")
    print(f"⚔️ صفقات كانت ستنفذ (BUY/SELL): {active_intents}")
    print("-" * 30)
    print(f"✅ صفقات ناجحة إحصائياً: {win}")
    print(f"❌ صفقات خاسرة إحصائياً: {loss}")
    print(f"🎯 نسبة النجاح المتوقعة: {win_rate:.2f}%")
    print("-" * 30)
