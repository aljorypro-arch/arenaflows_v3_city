"""
🔍 مسبر الإدراك (Cognition Probe)
================================

أداة سريعة لقراءة أحدث مسار تفكير (Thought Trace) تم تسجيله بواسطة الـ Archivist.
"""

import json
import os
from datetime import datetime

LOG_PATH = r"D:\SovereignCanvas\arenaflows_v2_city\logs\cognition_trace.log"

def probe():
    if not os.path.exists(LOG_PATH):
        print("\n❌ لم يتم العثور على سجلات إدراكية بعد.")
        print("💡 تأكد من تشغيل `scripts/reign_sovereign_v3_event.py` وانتظار أول جلسة محكمة.")
        return

    try:
        with open(LOG_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()
            if not lines:
                print("\n⚪ سجل الإدراك فارغ حالياً.")
                return
            
            # جلب آخر سجل
            last_trace = json.loads(lines[-1])
            
            print("\n" + "="*60)
            print(f"🧠 أحدث سجل تفكير | الجلسة: {last_trace['session_id']}")
            print(f"⏰ التوقيت: {last_trace['timestamp']}")
            print("-" * 60)
            
            verdict = last_trace['final_verdict']
            print(f"⚖️ الحكم النهائي: {verdict['decision']} | الثقة: {verdict['confidence']}")
            print(f"📡 الوضع: {verdict['mode']}")
            print("-" * 60)
            
            print("👨‍⚖️ مبررات القضاة (Reasoning Trace):")
            for trace in last_trace['reasoning_trace']:
                icon = "✅" if "BUY" in trace['vote'] else "❌" if "SELL" in trace['vote'] else "⚪"
                print(f"\n{icon} القاضي: {trace['judge']}")
                print(f"   ⮑ التصويت: {trace['vote']} ({trace['confidence']})")
                print(f"   ⮑ التبرير: {trace['reason']}")
            
            print("="*60 + "\n")

    except Exception as e:
        print(f"⚠️ خطأ أثناء قراءة السجل: {e}")

if __name__ == "__main__":
    probe()

