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
import os
import sys

# Legacy SwingMACD imports removed. Core now uses v14 Sovereign via lazy import.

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
    def __init__(self, name: str,version: str, bus: MessageBus) -> None:
        self.name: str = name
        self.version: str = version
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
        
        # 🧠 ذاكرة السيادة (Global Signal Memory)
        # لتجنب تكرار الإشارة لنفس الشمعة الزمنية
        self.last_signal_ts: Optional[str] = None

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

    async def setup(self) -> None:
        """تهيئة الاشتراكات والروابط الخاصة بالوكيل."""
        pass

    def is_new_signal(self, current_ts: str) -> bool:
        """
        🛡️ فحص سيادي: هل هذه إشارة جديدة لشمعة جديدة؟
        تستخدم لمنع تكرار الإشارات لنفس الشمعة.
        """
        if self.last_signal_ts == current_ts:
            return False
            
        self.last_signal_ts = current_ts
        return True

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
                self.ohlcv_data[k].appendleft(p[k])

    async def emit(self, topic: str, payload: Any, priority: int = 1) -> None:
        """إرسال رسالة عبر الناقل المركزي."""
        await self.bus.publish(topic, payload, sender=self.name, priority=priority)

    def subscribe(self, topic: str, callback: Any) -> None:
        """الاشتراك في أحداث معينة عبر الناقل."""
        self.bus.subscribe(topic, callback)

    # ==========================================
    # ⚖️ SOVEREIGN CONSENSUS & TREND LOGIC
    # ==========================================
    # ==========================================
    # ⚖️ SOVEREIGN CONSENSUS & TREND LOGIC
    # ==========================================
    def get_swing_analysis(self) -> Dict[str, Any]:
        """
        🌊 تحليل سيادي للاتجاه باستخدام SwingMACD_v14_Sovereign مع ذاكرة مؤقتة (Caching).
        """
         # Lazy Import to avoid circular dependency issues during initialization if any
        try:
            # Fix import path if needed (logic from previous Strategy fixes)
            swingmacd_dir_14 = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'libraries/indicators/swingmacd/14'))
            if swingmacd_dir_14 not in sys.path:
                sys.path.append(swingmacd_dir_14)
            from swingmacd_v14_sovereign import SwingMACD_v14_Sovereign
        except ImportError:
            self.logger.error("Failed to import SwingMACD_v14_Sovereign")
            return {
                "market_intent": "UNKNOWN",
                "trend": "UNKNOWN",
                "bars_since_change": 0
            }

        df = self.get_df()
        if len(df) < 50:
            return {
                "market_intent": "INITIALIZING",
                "trend": "UNKNOWN",
                "bars_since_change": 0
            }

        current_ts = self.ohlcv_data['timestamp'][0]
        if hasattr(self, '_swing_cache') and self._swing_cache.get('ts') == current_ts:
            return self._swing_cache['result']

        engine = SwingMACD_v14_Sovereign()
        # v14 returns a DataFrame
        try:
            results_df = engine.calculate(df)
        except Exception as e:
            self.logger.error(f"Engine Calculation Error: {e}")
            return {"market_intent": "ERROR", "trend": "ERROR", "bars_since_change": 0}

        if results_df.empty:
            res = {
                "market_intent": "UNKNOWN",
                "trend": "UNKNOWN",
                "bars_since_change": 0
            }
            self._swing_cache = {'ts': current_ts, 'result': res}
            return res

        last = results_df.iloc[-1]
        
        # --- DERIVE v10-Like State from v14 Data ---
        
        # 1. Trend (MACD > Signal)
        macd = last.get('macd', 0)
        signal = last.get('signal', 0)
        trend = "BULLISH" if macd > signal else "BEARISH"
        
        # 2. Market Intent (from Pattern)
        pattern = last.get('ew_pattern', 'UNKNOWN')
        market_intent = "RANGE"
        if pattern == "IMPULSE":
            market_intent = "TRENDING" # or IMPULSE
        elif pattern == "CORRECTIVE":
            market_intent = "CORRECTION"
            
        # 3. Bars Since Change (Iterate backwards)
        # We count how many bars the trend has been consistent
        bars_since_change = 0
        # Iterate backwards from second to last item
        # limit lookback to 100 to stay fast
        for i in range(len(results_df) - 2, max(-1, len(results_df) - 100), -1):
            row = results_df.iloc[i]
            prev_trend = "BULLISH" if row['macd'] > row['signal'] else "BEARISH"
            if prev_trend == trend:
                bars_since_change += 1
            else:
                break

        res = {
            "market_intent": market_intent,
            "trend": trend,
            "bars_since_change": bars_since_change
        }

        self._swing_cache = {'ts': current_ts, 'result': res}
        return res

    async def can_i_vote(self, decision: Dict[str, Any], symbol: str) -> Dict[str, Any]:
        """
        🛡️ الفلتر السيادي الإلزامي: يمنع الانتحار البرمجي وعكس الاتجاه.
        تم تحريره لاستعادة "الجوهر الهجومي" (22% PnL Core).
        """
        if decision.get('direction') == "WAIT":
            return decision

        analysis = self.get_swing_analysis()
        market_intent = analysis["market_intent"]
        trend = analysis["trend"]
        
        # 🧩 استخراج التصنيف الداخلي (Internal Classification)
        internal_class = decision.get('internal_classification', 'REGULAR')

        # حفظ التعليق الأصلي ودمج ختم السيادة (للاستقرار) مع فصله تقنياً
        original_comment = decision.get('comment', '')
        sovereign_stamp = f"⚖️ [Internal: {internal_class}] | {market_intent} | {trend}"

        # ⚔️ SOVEREIGN ENFORCEMENT PROTOCOL
        direction = decision.get('direction')
        is_exit_call = decision.get('is_exit', False) # رصد ما إذا كان الطلب هو "خروج"
        
        if direction == "SELL" and trend == "BULLISH" and not is_exit_call:
            return {
                'direction': "WAIT",
                'confidence': 1.0,
                'comment': f"sovereign_filter : 🚫 حظر سيادي: ممنوع البيع والترند صاعد! | {internal_class}",
                'is_exit': False,
                'is_sideways': False,
                'bypass_trend_filter': False,
                'internal_classification': internal_class
            }

        if direction == "BUY" and trend == "BEARISH" and not is_exit_call:
            return {
                'direction': "WAIT",
                'confidence': 1.0,
                'comment': f"sovereign_filter : 🚫 حظر سيادي: ممنوع الشراء والترند هابط! | {internal_class}",
                'is_exit': False,
                'is_sideways': False,
                'bypass_trend_filter': False,
                'internal_classification': internal_class
            }

        # --- Stamp Approval for Valid Votes ---
        # We replace the original comment with the structured Sovereign format if requested, 
        # or append at least the stamp.
        if original_comment:
            decision['comment'] = f"{original_comment} | {sovereign_stamp}"
        else:
            decision['comment'] = sovereign_stamp
            
        decision['sovereign_filter'] = sovereign_stamp
        decision['internal_classification'] = internal_class
        return decision
 