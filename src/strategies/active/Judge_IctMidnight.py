import asyncio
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
        self.logger.info(f'[Judge_IctMidnight] ⚖️ تم تنصيب القاضي ICT Midnight في المحكمة.')

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        symbol = symbol or "BTCUSDT"
        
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
             # Try to find the closest candle if 00:00 is missing
             midnight_row = current_df[current_df['time_ny'] >= midnight_time].head(1)

        if midnight_row.empty:
            return await self._format_verdict("WAIT", 0, "لم يتم العثور على سعر افتتاح منتصف الليل")

        midnight_price = float(midnight_row.iloc[0]['open'])
        current_price = float(df['close'].iloc[-1])
        
        # 3. AI Consultation (with Confidence Score)
        data_context = df[['open', 'high', 'low', 'close']].tail(5).to_string()
        ai_result = await self._ask_ai_judgement(data_context, midnight_price, current_price)
        
        if not ai_result:
            return await self._format_verdict("WAIT", 0, "فشل الاتصال بمحرك الذكاء الصناعي")

        direction = ai_result.get('decision', 'WAIT')
        confidence = float(ai_result.get('confidence', 0))
        reasoning = ai_result.get('reasoning', '')

        # ⚖️ Rule Enforcement: If confidence < 70, judge stays neutral
        if confidence < 70:
            return await self._format_verdict("WAIT", confidence, f"ثقة منخفضة ({confidence}%): {reasoning}")

        return await self._format_verdict(direction, confidence, reasoning)

    async def _ask_ai_judgement(self, data_context: str, midnight_price: float, current_price: float) -> Optional[Dict]:
        prompt = f"""
أنت الآن "قاضي سيادي" في محكمة ArenaFlows. تخصصك هو قانون ICT (Time & Price).

القاعدة:
- السعر تحت منتصف الليل ({midnight_price}) = شراء (Discount).
- السعر فوق منتصف الليل ({midnight_price}) = بيع (Premium).

الوضع الحالي:
- السعر الحالي: {current_price}
- آخر شموع:
{data_context}

المطلوب إعطاء حكمك النهائي ونسبة ثقتك (0-100).
أجب بصيغة JSON فقط:
{{
    "decision": "BUY/SELL/WAIT",
    "confidence": 00,
    "reasoning": "سبب الحكم باختصار باللغة العربية"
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
