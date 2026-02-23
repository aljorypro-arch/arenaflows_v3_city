import os
import json
import asyncio
import sys
from datetime import datetime

# إضافة مسار المشروع للوصول إلى core
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

try:
    from src.core.ai_bridge import AIBridge
except ImportError:
    # نسخة احتياطية في حال تعذر الوصول للـ core (لضمان الاستقلال)
    class AIBridge:
        async def ask(self, prompt, context):
            # نسخة احتياطية آمنة ضد أخطاء الدمج
            return type('obj', (object,), {
                'verdict': 'WAIT', 
                'reasoning': 'Bridge not found (Fallback)', 
                'evidence': 'Import Error'
            })()

class InvestigatorBrain:
    def __init__(self):
        self.bridge = AIBridge()

    async def investigate(self, event_folder):
        """قراءة الأدلة من المجلد والتحقيق عبر الـ LLM (للمراقب التلقائي)"""
        print(f"🧠 Investigator Brain: Analyzing Evidence in {event_folder}...")

        context_path = os.path.join(event_folder, "context.json")
        if not os.path.exists(context_path):
            print(f"⚠️ Context file not found in {event_folder}")
            return

        with open(context_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        response = await self.live_investigate(data)

        # توليد التقرير المكتوب
        self.generate_report(event_folder, response, data)

        # تصدير ملف الحكم للقاضي (للتوافق مع النظام القديم إذا لزم الأمر)
        verdict_data = {
            "verdict": response.verdict,
            "confidence": getattr(response, 'confidence', 85),
            "reasoning": getattr(response, 'reasoning', ''),
            "timestamp": datetime.utcnow().isoformat()
        }
        with open(os.path.join(event_folder, "verdict.json"), "w") as f:
            json.dump(verdict_data, f, indent=2)
        
        return response

    async def live_investigate(self, data: dict):
        """تحقيق لحظي مباشر بناءً على البيانات دون الحاجة لملفات"""
        prompt = self.generate_sovereign_prompt(data)
        try:
            # تحويل البيانات إلى نص لتجنب أخطاء الدمج في الـ Bridge
            try:
                context_str = json.dumps(data, indent=2, ensure_ascii=False)
            except:
                context_str = str(data)
            response = await self.bridge.ask(prompt, context_str)
            # التأكد من وجود الحقول المطلوبة
            if not hasattr(response, 'verdict'): response.verdict = "WAIT"
            if not hasattr(response, 'confidence'): response.confidence = 60
            if not hasattr(response, 'reasoning'): response.reasoning = "No reasoning provided."
            return response
        except Exception as e:
            print(f"❌ AI Bridge Error: {e}")
            return type('obj', (object,), {
                'verdict': 'WAIT',
                'confidence': 0,
                'reasoning': f"Error: {str(e)}"
            })()

    def generate_sovereign_prompt(self, data):
        """بناء البرومبت الاحترافي"""
        trigger = data.get("trigger_event", {})
        market = data.get("market_context", {})
        funding = data.get("funding_data", {})

        prompt = f"""
        INVESTIGATION REQUEST:
        Detected a {trigger.get('type')} event. 
        Direction: {trigger.get('direction')}
        Magnitude: {trigger.get('change_percent')}%
        
        Current Market Stats:
        - Price: {market.get('current_price')}
        - 24h Volume: {market.get('volume_24h')}
        - Funding Rate: {funding.get('lastFundingRate')}
        
        Your Task:
        Analyze if this movement is a "Liquidity Trap", "News Driven", or "Organic Breakout".
        Provide your final verdict and reasoning.
        """
        return prompt

    def generate_report(self, event_folder, response, data):
        """حفظ التقرير النهائي في مجلد الحدث"""
        # التأكد من وجود الحقول المطلوبة لتجنب خطأ السلسلة النصية
        reasoning = getattr(response, 'reasoning', 'No reasoning provided.')
        evidence = getattr(response, 'evidence', 'No evidence provided.')
        verdict = getattr(response, 'verdict', 'WAIT')

        report_content = f"""# 🏛️ التقرير الاستخباراتي السيادي (Intelligence Report)

**تاريخ التحقيق:** {datetime.utcnow().isoformat()}
**مجلد العمل:** `{event_folder}`

---

## 🔍 الخلاصة والحكم (The Verdict)
**الحالة:** `{verdict}`

### 🗣️ التعليل (Reasoning)
{reasoning}

### 📊 الأدلة (Evidence)
{evidence}

---

## 📈 بيانات السوق اللحظية
- **نوع الحركة:** {data.get('trigger_event', {}).get('type', 'Unknown')} ({data.get('trigger_event', {}).get('direction', 'N/A')})
- **النسبة:** {data.get('trigger_event', {}).get('change_percent', 0)}%
- **سعر السوق:** {data.get('market_context', {}).get('current_price', 0)}
- **معدل التمويل:** {data.get('funding_data', {}).get('lastFundingRate', 'N/A')}

---
**تم التوليد بواسطة: Investigator Brain V1.0**
"""
        report_path = os.path.join(event_folder, "report.md")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_content)

        print(f"✅ Intelligence Report Generated: {report_path}")

# اختبار سريع (إذا تم تشغيله منفرداً)
if __name__ == "__main__":
    brain = InvestigatorBrain()
    # ابحث عن آخر مجلد في events
    if os.path.exists("events"):
        folders = sorted([os.path.join("events", d) for d in os.listdir("events") if os.path.isdir(os.path.join("events", d))])
        if folders:
            asyncio.run(brain.investigate(folders[-1]))
