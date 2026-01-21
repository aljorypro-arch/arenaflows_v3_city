import asyncio
from typing import List, Dict, Optional
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

class OracleAgent(BaseAgent):
    """
    عقل الأوراكل (The Oracle Agent).
    المسؤول عن رصد أنماط "ضربة الملك" وتدفق السيولة.
    """
    def __init__(self, name: str, bus: MessageBus):
        super().__init__(name, bus)
        self.candles = [] # تخزين محلي لآخر الشموع للتحليل
        self.trend = "NEUTRAL"
        self.last_signal = None

    async def setup(self):
        self.logger.info("العقل الاستشاري (Oracle) مستعد لرصد 'ضربة الملك'...")
        self.subscribe("market.ohlcv", self.on_ohlcv)
        # الاشتراك في طلبات المحكمة الرسمية
        self.subscribe("court.request_testimony", self.on_court_request)

    async def on_court_request(self, event: ArenaEvent):
        """الرد على طلب المحكمة الرسمي بناءً على رصد CRT."""
        payload = event.payload
        case_id = payload.get("case_id")
        
        # إذا كانت هناك إشارة "ضربة ملك" حديثة، نشهد بها
        action = "WAIT"
        conf = 0.5
        
        if self.trend == "BULLISH":
            action = "BUY"
            conf = 0.8
        elif self.trend == "BEARISH":
            action = "SELL"
            conf = 0.8

        await self.emit("court.testimony", {
            "case_id": case_id,
            "action": action,
            "confidence": conf,
            "reason": f"Oracle Market Structure is {self.trend}"
        })

    async def on_ohlcv(self, event: ArenaEvent):
        """تحليل هيكلية السوق عند وصول شمعة جديدة."""
        data = event.payload
        self.candles.append(data)
        if len(self.candles) > 50:
            self.candles.pop(0)

        if len(self.candles) < 5:
            return

        # 1. رصد أنماط هيكلية السعر (لأغراض الشهادة القضائية فقط)
        crt_signal = self.detect_crt()
        if crt_signal:
            self.logger.info(f"👑 رصد نمط 'ضربة الملك' (CRT): {crt_signal['description']}")
            # لا نرسل إشارة تنفيذية للحاكم، بل نحتفظ بها للشهادة عند الطلب

        # 2. رصد تحول الهيكل (MSS)
        mss_status = self.check_mss()
        if mss_status != self.trend:
            self.trend = mss_status
            await self.emit("oracle.structure_shift", {
                "new_trend": self.trend,
                "reason": "Market Structure Shift (MSS) detected"
            })

    def detect_crt(self) -> Optional[Dict]:
        """منطق ضربة الملك: شمعة أم -> شمعة داخلية -> اختراق."""
        # [A, B, C]
        a, b, c = self.candles[-3], self.candles[-2], self.candles[-1]
        
        # شمعة أم هابطة (A)
        is_mother = a['close'] < a['open']
        # شمعة داخلية (B)
        is_inside = b['high'] < a['high'] and b['low'] > a['low']
        # اختراق للأعلى (C)
        is_strike = c['close'] > a['high']

        if is_mother and is_inside and is_strike:
            return {
                "type": "CRT_STRIKE_LONG",
                "description": "Candle Range Theory Bullish Breakout",
                "confidence": 0.92,
                "level": a['high']
            }
        return None

    def check_mss(self) -> str:
        """رصد تحول الهيكلية (تبسيط للمنطق القديم)."""
        # إذا كان الإغلاق الحالي أعلى من أعلى قمة في آخر 20 شمعة
        current_close = self.candles[-1]['close']
        recent_highs = [c['high'] for c in self.candles[-20:-1]]
        
        if current_close > max(recent_highs):
            return "BULLISH"
        elif current_close < min([c['low'] for c in self.candles[-20:-1]]):
            return "BEARISH"
        return self.trend
