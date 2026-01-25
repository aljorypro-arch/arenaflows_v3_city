import asyncio
import logging
import pandas as pd
from collections import deque
from abc import ABC, abstractmethod
from typing import Any, Optional, Dict, List
from .bus import MessageBus, ArenaEvent
from .ai_bridge import AIBridge, TAInterface
from .economic_bridge import EconomicInterface
from .legacy_bridges import BankInterface, ContextInterface, AuditorInterface, WaveInterface
from types import SimpleNamespace

from dataclasses import dataclass,field

# @dataclass
# class AIResponse:
#     verdict: str
#     reasoning: str = ""
#     evidence: List[str] = field(default_factory=list)
#     confidence: Optional[float] = None
#     source: Optional[str] = None

class BaseAgent(ABC):
    """
    الوكيل الأساسي (Base Agent) - الإصدار المحسن للأداء.
    """
    def __init__(self, name: str, bus: MessageBus) -> None:
        self.name: str = name
        self.bus: MessageBus = bus
        self._simulation_mode: bool = True 
        
        # حقن محاكي الذكاء لسرعة المحاكاة
        self._init_ai()
            
        self.ta: TAInterface = TAInterface()
        self.economic: EconomicInterface = EconomicInterface()
        self.bank: BankInterface = BankInterface()
        self.context: ContextInterface = ContextInterface()
        self.audit: AuditorInterface = AuditorInterface()
        self.wave: WaveInterface = WaveInterface()
        
        # كائنات مساعدة إضافية لدعم V6
        self.market = self.context # افتراض أن السوق جزء من السياق
        self.history = self.audit  # افتراض أن التاريخ جزء من التدقيق
        self.logger: logging.Logger = logging.getLogger(f"ArenaFlows.Agent.{name}")
        self._task: Optional[asyncio.Task] = None
        
        # استخدام deque لسرعة فائقة في الإدراج والحذف (O(1))
        # نحدد الحد الأقصى بـ 200 شمعة وهو كافٍ لمعظم المؤشرات
        self.ohlcv_data: dict = {
            "open": deque(maxlen=2000),
            "high": deque(maxlen=2000),
            "low": deque(maxlen=2000),
            "close": deque(maxlen=2000),
            "volume": deque(maxlen=2000),
            "timestamp": deque(maxlen=2000)
        }
        self.vars: dict = {}
        
        # الفريمات الزمنية المطلوبة للوكيل (مهم للتشغيل الحي)
        self.required_timeframes: list[str] = ["1m"]

    def _init_ai(self):
        """تهيئة AI بناءً على وضع المحاكاة"""
        if self._simulation_mode:
            class MockAI:
                async def ask(self, prompt): 
                    return SimpleNamespace(
                        verdict="BUY",
                        reasoning="Simulation mode: auto-approval",
                        evidence=["mock-signal", "simulation-mode"],
                        confidence=1.0,
                        source="MockAI"
                    )
                async def synthesize(self, context):
                    return "Mock synthesis for simulation mode."
            self.ai = MockAI()
        else:
            self.ai = AIBridge()

    @property
    def simulation_mode(self):
        return self._simulation_mode
    
    @simulation_mode.setter
    def simulation_mode(self, value: bool):
        """تحديث وضع المحاكاة وإعادة تهيئة AI"""
        if self._simulation_mode != value:
            self._simulation_mode = value
            self._init_ai()
            self.logger.info(f"Simulation mode changed to: {value}")

    async def run(self) -> None:
        """بدء تشغيل الوكيل وتسجيله في النظام."""
        self.logger.info(f"الوكيل [{self.name}] في وضع التشغيل.")
        self.subscribe("market.ohlcv", self.on_market_ohlcv_sync)
        await self.setup()

    async def on_market_ohlcv_sync(self, event: ArenaEvent):
        """تحديث بيانات السوق المحلية للوكيل بكفاءة."""
        p = event.payload
        for k in self.ohlcv_data:
            if k in p:
                # deque تقوم بإخراج القديم تلقائياً بفضل maxlen
                self.ohlcv_data[k].appendleft(p[k])

    def get_df(self) -> pd.DataFrame:
        """تحويل البيانات المخزنة إلى DataFrame متوافق مع pandas_ta."""
        # Support for Scanner/Backtest where ohlcv_data is directly a DataFrame
        if isinstance(self.ohlcv_data, pd.DataFrame):
            return self.ohlcv_data

        # نحتاج لترتيب البيانات زمنياً (الأقدم للأحدث) للتحليل التقني
        data = {k: list(reversed(self.ohlcv_data[k])) for k in self.ohlcv_data}
        df = pd.DataFrame(data)
        # التأكد من أنواع البيانات (ما عدا التوقيت)
        for col in df.columns:
            if col != "timestamp":
                df[col] = pd.to_numeric(df[col], errors='coerce')
        return df

    def get_ohlcv(self, type: str, index: int) -> Any:
        """جلب قيمة من بيانات السوق المحلية."""
        try:
            # Support for Scanner where ohlcv_data is a DataFrame
            if isinstance(self.ohlcv_data, pd.DataFrame):
                # DataFrame is stored Oldest -> Newest
                # index 0 means Latest, so we access -1
                target_pos = -(index + 1)
                return self.ohlcv_data[type].iloc[target_pos]
            
            # Standard Deque Access (index 0 is Latest)
            return self.ohlcv_data[type][index]
        except:
            if type == "timestamp": return "NOW"
            return 0.0

    async def ask_agent(self, agent_name: str, method: str, *args):
        """طلب معلومات من وكيل آخر (محاكاة للسرعة في طي الزمان)."""
        if agent_name == "chronos":
            return True # افتراض أننا دائماً في نافذة الذهب للتبسيط حالياً
        if agent_name == "court" and method == "get_testimony":
            # محاكاة رد WaveJudge لتمكين WhaleHunter من العمل
            class MockTestimony: bias = "BULLISH"
            return MockTestimony()
        return None

    @abstractmethod
    async def setup(self) -> None:
        """تهيئة الاشتراكات والروابط الخاصة بالوكيل."""
        pass

    async def emit(self, topic: str, payload: Any, priority: int = 1) -> None:
        """إرسال رسالة عبر الناقل المركزي."""
        await self.bus.publish(topic, payload, sender=self.name, priority=priority)

    def subscribe(self, topic: str, callback: Any) -> None:
        """الاشتراك في أحداث معينة عبر الناقل."""
        self.bus.subscribe(topic, callback)
