import asyncio
import os
import pandas as pd
import pytz
import requests
import json
from typing import Dict, Any, Optional
from src.core.agent import BaseAgent
from src.tools.debugger.debugger_core import get_debugger

class Judge_IctMidnight(BaseAgent):
    """
    🏛️ ⚖️ Judge ICT Midnight Open (Liquidity & Time Law)
    
    عقيدة القاضي:
    يعتمد هذا القاضي على قاعدة ICT المقدسة: "سعر افتتاح منتصف ليل نيويورك".
    - السعر تحت الافتتاح = Buy (Discount zone for smart money)
    - السعر فوق الافتتاح = Sell (Premium zone for smart money)
    يتم استشارة الذكاء الصناعي لتقدير الزخم ونسبة الثقة.
    """

    async def setup(self):
        self.required_timeframes = ['15m']
        self.ollama_url = "http://127.0.0.1:11434/api/chat"
        self.model = "qwen2.5:latest"
        self.debugger = get_debugger()
        
        # 🧠 Sovereign Knowledge Loading
        self.knowledge_data = {}
        try:
            intel_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "intelligence")
            kb_path = os.path.join(intel_dir, "knowledge_base.json")
            cb_path = os.path.join(intel_dir, "court_brief.json")
            
            if os.path.exists(kb_path):
                with open(kb_path, 'r', encoding='utf-8') as f:
                    self.knowledge_data['kb'] = json.load(f)
            if os.path.exists(cb_path):
                with open(cb_path, 'r', encoding='utf-8') as f:
                    self.knowledge_data['cb'] = json.load(f)
            
            self.logger.info(f'[Judge_IctMidnight] 🧠 تم حشو الذاكرة السيادية بنجاح.')
        except Exception as e:
            self.logger.error(f"Failed to load Sovereign Knowledge: {e}")

        self.logger.info(f'[Judge_IctMidnight] ⚖️ تم تنصيب القاضي ICT Midnight في المحكمة.')

    async def get_verdict(self, symbol: str = "BTCUSDT", my_pos: Dict = None, **kwargs) -> Dict:
        """
        Calculates a trading verdict based on ICT Midnight Open logic.
        """
        symbol = symbol or kwargs.get('symbol', 'BTCUSDT')
        self.logger.info(f"[Judge_IctMidnight] ⚖️ Consulting ICT Law for {symbol} (NY Midnight Logic)...")
        
        # 1. Fetch Data
        from src.court2.data_warehouse import warehouse
        df = warehouse.get_df(symbol, "15m")
        
        if df is None or len(df) < 50:
            return await self._format_verdict("WAIT", 0, "تحمية البيانات... (Warmup)")

        # 2. Calculate Midnight Open (NY Time)
        current_df = df.copy()
        current_df['time'] = pd.to_datetime(current_df.index)
        ny_tz = pytz.timezone('America/New_York')
        current_df['time_ny'] = current_df['time'].dt.tz_localize('UTC').dt.tz_convert(ny_tz)
        
        last_time = current_df['time_ny'].iloc[-1]
        midnight_time = last_time.replace(hour=0, minute=0, second=0, microsecond=0)
        
        midnight_row = current_df[current_df['time_ny'] == midnight_time]
        if midnight_row.empty:
             midnight_row = current_df[current_df['time_ny'] >= midnight_time].head(1)

        if midnight_row.empty:
            return await self._format_verdict("WAIT", 0, "لم يتم العثور على سعر افتتاح منتصف الليل")

        midnight_price = float(midnight_row.iloc[0]['open'])
        current_price = float(df['close'].iloc[-1])
        
        # 👑 SOVEREIGN RULE ENFORCEMENT (Mandatory Direction)
        # Price ABOVE Midnight = SELL Only (Premium)
        # Price BELOW Midnight = BUY Only (Discount)
        mandatory_direction = "SELL" if current_price > midnight_price else "BUY"
        zone_type = "PREMIUM" if mandatory_direction == "SELL" else "DISCOUNT"
        
        self.logger.info(f"[Judge_IctMidnight] ⚖️ Mandatory Direction: {mandatory_direction} ({zone_type}) | P: {current_price} vs M: {midnight_price}")

        # 3. AI Consultation (with Mandated Direction)
        data_context = df[['open', 'high', 'low', 'close']].tail(24).to_string()
        ai_result = await self._ask_ai_judgement(data_context, midnight_price, current_price, mandatory_direction)
        
        if not ai_result:
            return await self._format_verdict("WAIT", 0, "فشل الاتصال بمحرك الذكاء الصناعي")

        ai_direction = ai_result.get('decision', 'WAIT')
        confidence = float(ai_result.get('confidence', 0))
        reasoning = ai_result.get('reasoning', '')

        # ⚖️ VALIDATION: If AI contradicts mandatory ICT law, force WAIT
        if ai_direction != mandatory_direction and ai_direction != "WAIT":
            self.logger.warning(f"[Judge_IctMidnight] ⚠️ AI Hallucination detected! AI suggested {ai_direction} in {zone_type} zone. Forcing WAIT.")
            return await self._format_verdict("WAIT", confidence, f"محاولة مخالفة لقانون ICT (تنبيه هلوسة): {reasoning}")

        if confidence < 70:
            return await self._format_verdict("WAIT", confidence, f"ثقة منخفضة ({confidence}%): {reasoning}")

        return await self._format_verdict(ai_direction, confidence, reasoning)

    async def _ask_ai_judgement(self, data_context: str, midnight_price: float, current_price: float, mandatory_direction: str) -> Optional[Dict]:
        # 🧠 Full Core Injection (100% Alignment with Sultan Logic)
        kb_data = self.knowledge_data.get('kb', {})
        cb_data = self.knowledge_data.get('cb', {})
        
        # Extract Agent Comprehension
        kb_summary = kb_data.get('agent_comprehension', '')
        cb_summary = cb_data.get('agent_comprehension', '')
        
        # Extract & Format Judicial Intents (The Missing Piece for 100% Match)
        kb_intents = kb_data.get('judicial_intents', [])
        cb_intents = cb_data.get('judicial_intents', [])
        all_intents = kb_intents + cb_intents
        intents_context = json.dumps(all_intents, ensure_ascii=False, indent=2)
        
        prompt = f"""
[الرتبة السيادية]
أنت "المحقق الجنائي الأعلى" و"قاضي التداول السيادي" في ArenaFlows. حكمك قطعي ومبني على الأدلة القانونية والحكمة المكتسبة.

[الذاكرة والوعي السيادي - مُكتسب من الدروس]
{kb_summary}
{cb_summary}

[النوايا وقواعد الاستراتيجية المستخرجة (The Judicial Intents)]:
{intents_context}

[القانون الأساسي: ICT Midnight Open]
- السعر المرجعي (افتتاح منتصف الليل): {midnight_price}
- القاعدة: التداول "Premium" (فوق الخط) للبيع فقط، والتداول "Discount" (تحت الخط) للشراء فقط.

[الوضعية الجنائية الحالية]:
- السعر الحالي: {current_price}
- المنطقة القانونية: {"PREMIUM (SELL/WAIT Only)" if mandatory_direction == "SELL" else "DISCOUNT (BUY/WAIT Only)"}
- الاتجاه الإلزامي حسب القانون: {mandatory_direction}

[الأدلة الفنية (آخر 24 شمعة)]:
{data_context}

[المهمة القضائية]:
بصفتك "محققاً خبيراً" (مُحصّن بالوعي والنوايا السيادية المذكور أعلاه):
1. قم بتحليل "النية" (Intent) خلف حركة السعر، مطابقةً إياها مع "النوايا" المذكورة في الذاكرة السيادية.
2. ابحث عن "الادعاء" (Claim) بوجود فجوات (FVG) أو سحب سيولة (Sweep) أو "رجة" يدعم الاتجاه الإلزامي.
3. قدم "الدليل" (Evidence) على أن الزخم يتماشى مع القانون وحكمة الدروس المكتسبة (Intents -> Claims -> Evidence).
4. إذا وجد أي تعارض بين حركة السعر والقوة الإلزامية ({mandatory_direction})، احكم فوراً بـ "WAIT".

أجب بصيغة JSON فقط:
{{
    "decision": "{mandatory_direction} OR WAIT",
    "confidence": 0-100,
    "reasoning": "تقرير جنائي كامل (النية + الادعاء + الدليل) يربط حركة السعر الحالية بالقواعد المستخرجة في الذاكرة السيادية"
}}
"""
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "format": "json"
        }
        
        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(None, lambda: requests.post(self.ollama_url, json=payload))
            return json.loads(response.json()['message']['content'])
        except Exception as e:
            self.logger.error(f"AI Error in Judge_IctMidnight: {e}")
            return None

    async def _format_verdict(self, direction: str, confidence: float, comment: str) -> Dict:
        verdict = {
            'direction': direction,
            'confidence': confidence,
            'comment': f"🏛️ [ICT LAW] {comment}"
        }
        self.logger.info(f"📜 [Judge_IctMidnight Verdict]: {verdict}")
        return verdict
