import sqlite3
import json

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court\judicial_memory.db"

def diagnose_all_aggressive_intents():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT case_id, full_payload FROM cases")
    rows = cursor.fetchall()
    conn.close()
    
    results = []
    
    for case_id, payload_str in rows:
        try:
            payload = json.loads(payload_str)
            testimonies = payload.get("testimonies", [])
            if not testimonies: continue
            
            # نية الصياد هي دائماً الشهادة الأولى
            hunter_name = testimonies[0].get("judge_name")
            hunter_intent = testimonies[0].get("action")
            verdict = payload.get("verdict_action")
            
            # نحن نهتم فقط عندما كان الصياد يريد دخول السوق (BUY/SELL)
            if hunter_intent in ["BUY", "SELL"]:
                # معرفة قرار Chronos
                chronos_action = "Not Found"
                for t in testimonies:
                    if t.get("judge_name") == "Chronos":
                        chronos_action = t.get("action")
                        break
                
                # معرفة رأي القضاة الفنيين (Oracle & Wave)
                judges_opinions = []
                for t in testimonies:
                    if t.get("judge_name") in ["Oracle", "WaveJudge"]:
                        judges_opinions.append(f"{t.get('judge_name')}:{t.get('action')}")
                
                outcome = "✅ APPROVED" if verdict == hunter_intent else "❌ REJECTED"
                
                results.append({
                    "case_id": case_id,
                    "hunter": hunter_name,
                    "intent": hunter_intent,
                    "verdict": verdict,
                    "outcome": outcome,
                    "chronos": chronos_action,
                    "judges": ", ".join(judges_opinions)
                })
        except:
            continue
            
    return results

if __name__ == "__main__":
    data = diagnose_all_aggressive_intents()
    print(f"--- 🕵️ التشريح الجنائي لجميع محاولات الصيد ({len(data)} محاولة) ---")
    
    # تصنيف الأسباب
    rejected_by_chronos = 0
    rejected_by_judges = 0
    approved = 0
    
    for d in data:
        if d['outcome'] == "✅ APPROVED":
            approved += 1
        else:
            # إذا كان Chronos قال WAIT/NEUTRAL فهو العائق الزمني
            if d['chronos'] in ["WAIT", "NEUTRAL", "HOLD"]:
                rejected_by_chronos += 1
            else:
                rejected_by_judges += 1

    print(f"✅ تم قبول وتنفيذ: {approved}")
    print(f"⏳ رُفضت بسبب 'حارس الوقت' (خارج النافذة): {rejected_by_chronos}")
    print(f"⚖️ رُفضت بسبب 'إجماع القضاة' (ضعف فني): {rejected_by_judges}")
    print("-" * 50)
    
    # عرض عينة من المرفوضين زمنياً
    print("📋 عينة من الصفقات التي منعها 'حارس الوقت' (Chronos Veto):")
    sample_chrono = [d for d in data if d['chronos'] in ["WAIT", "NEUTRAL", "HOLD"]][:5]
    for s in sample_chrono:
        print(f"📍 {s['case_id']} | الصياد: {s['hunter']} ({s['intent']}) | القضاة: {s['judges']}")
