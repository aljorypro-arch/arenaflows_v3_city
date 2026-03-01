import os
import sqlite3
from typing import List, Dict

import json
import re
from datetime import datetime

def run_forensic(context: dict) -> dict:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    
    db_path = context.get('db_path', r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db")
    
    if not os.path.exists(db_path):
        return {"error": f"❌ قاعدة البيانات غير موجودة في: {db_path}"}
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT s.id, s.final_action, v.judge_name, v.direction, v.reason
            FROM sessions s
            JOIN votes v ON s.id = v.session_id
        """)
        rows = cursor.fetchall()
    except sqlite3.OperationalError as e:
        return {"error": f"❌ حدث خطأ أثناء استخراج السجلات: {e}"}
    finally:
        conn.close()
    
    sessions = {}
    for session_id, final_action, judge_name, direction, reason in rows:
        if session_id not in sessions:
            sessions[session_id] = {
                "case_id": session_id,
                "verdict": final_action,
                "testimonies": []
            }
        sessions[session_id]["testimonies"].append({
            "judge_name": judge_name,
            "action": direction,
            "reason": reason
        })
    
    results = []
    for s_id, payload in sessions.items():
        testimonies = payload["testimonies"]
        
        # البحث عن القاضي الرئيسي (Supreme أو Hunter أو Titan)
        hunter_testimony = next((t for t in testimonies if any(x in t["judge_name"] for x in ["Supreme", "Hunter", "Titan"])), None)
        if not hunter_testimony:
            continue
        
        hunter_name = hunter_testimony["judge_name"]
        hunter_intent = hunter_testimony["action"]
        
        if hunter_intent in ["BUY", "SELL"]:
            # معرفة قرار Chronos (إذا كان موجوداً، وإلا نفترض أنه وافق إذا لم يمنع)
            chronos_testimony = next((t for t in testimonies if "Chronos" in t["judge_name"]), None)
            chronos_action = chronos_testimony["action"] if chronos_testimony else "BUY"
            
            # معرفة رأي القضاة الآخرين
            judges_opinions = [f"{t['judge_name']}:{t['action']}" for t in testimonies if t['judge_name'] not in [hunter_name, "Chronos", "MetaJudge"]]
            
            outcome = "✅ APPROVED" if payload["verdict"] == hunter_intent else "❌ REJECTED"
            
            results.append({
                "case_id": s_id,
                "hunter": hunter_name,
                "intent": hunter_intent,
                "verdict": payload["verdict"],
                "outcome": outcome,
                "chronos": chronos_action,
                "judges": ", ".join(judges_opinions)
            })
    
    # تصنيف الأسباب
    rejected_by_chronos = 0
    rejected_by_judges = 0
    approved = 0
    
    for d in results:
        if d['outcome'] == "✅ APPROVED":
            approved += 1
        else:
            if d['chronos'] in ["WAIT", "NEUTRAL", "HOLD"]:
                rejected_by_chronos += 1
            else:
                rejected_by_judges += 1

    output = {
        "approved": approved,
        "rejected_by_chronos": rejected_by_chronos,
        "rejected_by_judges": rejected_by_judges,
        "results": results[:5] if results else []
    }
    
    return output