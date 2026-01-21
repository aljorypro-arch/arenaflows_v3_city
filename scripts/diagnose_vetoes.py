import sqlite3
import json

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court\judicial_memory.db"

def diagnose_19_cases():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT case_id, full_payload FROM cases")
    rows = cursor.fetchall()
    conn.close()
    
    rejection_details = []
    
    for case_id, payload_str in rows:
        try:
            payload = json.loads(payload_str)
            testimonies = payload.get("testimonies", [])
            if not testimonies: continue
            
            hunter_intent = testimonies[0].get("action")
            verdict = payload.get("verdict_action")
            
            # نحن نركز على الحالات التي أراد فيها الصياد البيع أو الشراء ولكن النتيجة كانت الانتظار
            if hunter_intent in ["BUY", "SELL"] and verdict == "WAIT":
                reason = payload.get("reason", "Mizan Denial (Rejected by Judges)")
                status = payload.get("status", "SUBMITTED")
                
                # فحص دور Chronos بالتحديد
                chronos_action = "Not Found"
                for t in testimonies:
                    if t.get("judge_name") == "Chronos":
                        chronos_action = t.get("action")
                        break
                
                rejection_details.append({
                    "case_id": case_id,
                    "hunter": testimonies[0].get("judge_name"),
                    "intent": hunter_intent,
                    "status": status,
                    "reason": reason,
                    "chronos": chronos_action
                })
        except:
            continue
            
    return rejection_details

if __name__ == "__main__":
    details = diagnose_19_cases()
    print(f"--- 🩺 تشريح أسباب الرفض لـ {len(details)} حالة هجومية ---")
    
    for i, d in enumerate(details, 1):
        print(f"{i}. [{d['case_id']}]")
        print(f"   🏹 الصياد: {d['hunter']} ({d['intent']})")
        print(f"   🏛️ الحالة: {d['status']}")
        print(f"   💬 السبب: {d['reason']}")
        print(f"   ⏳ Chronos: {d['chronos']}")
        print("-" * 40)
