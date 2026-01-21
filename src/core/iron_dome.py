import logging
from datetime import datetime
from typing import Dict, Any, Optional

# إعداد الـ Logger السيادي الخاص بالقبة
logger = logging.getLogger("ArenaFlows.Core.IronDome")

class IronDome:
    """
    🛡️ القبة الحديدية (The Iron Dome)
    طبقة الحماية القصوى (Supreme Protection Layer).
    
    المسؤوليات:
    1. مراقبة الخسائر اليومية (Daily Drawdown).
    2. تفعيل قاطع الدائرة (Circuit Breaker) عند الخطر.
    3. منع التداول في أوقات الأخبار الحمراء.
    """
    
    # الإعدادات الصارمة (Hard-Coded Limits)
    MAX_DAILY_DRAWDOWN_PERCENT = -3.0  # إيقاف عند خسارة 3%
    DEFCON_LEVEL = 5  # 5=Normal, 1=System Halted
    IS_ACTIVE = True  # مفتاح التشغيل العام
    
    _state: Dict[str, Any] = {
        "daily_pnl_percent": 0.0,
        "is_news_impact_high": False,
        "circuit_breaker_tripped": False,
        "reason": ""
    }

    @classmethod
    def update_pnl(cls, pnl_percent: float):
        """تحديث نسبة الربح/الخسارة اليومية."""
        cls._state["daily_pnl_percent"] = pnl_percent
        cls._check_health()

    @classmethod
    def set_news_status(cls, is_high_impact: bool):
        """تحديث حالة الأخبار."""
        cls._state["is_news_impact_high"] = is_high_impact
        # لا نوقف النظام بالكامل للأخبار، فقط نمنع الدخول الجديد (يتم فحصه في authorize)

    @classmethod
    def _check_health(cls):
        """فحص الصحة العامة للنظام."""
        if cls._state["daily_pnl_percent"] <= cls.MAX_DAILY_DRAWDOWN_PERCENT:
            cls.trip_circuit_breaker(f"Daily Drawdown Breach: {cls._state['daily_pnl_percent']}%")

    @classmethod
    def trip_circuit_breaker(cls, reason: str):
        """تفعيل قاطع الدائرة يدوياً أو آلياً."""
        cls._state["circuit_breaker_tripped"] = True
        cls._state["reason"] = reason
        cls.DEFCON_LEVEL = 1
        logger.critical(f"🛑 تم تفعيل القبة الحديدية! النظام مغلق. السبب: {reason}")

    @classmethod
    def reset(cls):
        """إعادة تعيين القبة (يتطلب قراراً سيادياً)."""
        cls._state["circuit_breaker_tripped"] = False
        cls._state["reason"] = ""
        cls.DEFCON_LEVEL = 5
        logger.info("🟢 تم إعادة تعيين القبة الحديدية. النظام يعمل.")

    @classmethod
    def authorize(cls, topic: str, payload: Any) -> bool:
        """
        🛂 نقطة التفتيش الرئيسية.
        هل يسمح بمرور هذا الحدث؟
        """
        # 1. إذا كانت القبة مطفأة، اسمح بالمرور
        if not cls.IS_ACTIVE:
            return True

        # 2. السماح دائماً برسائل النظام الحيوية (مثل التحديثات أو إلغاء القفل)
        if topic not in ["court.intent", "order.execute"]:
            return True

        # 3. فحص قاطع الدائرة (Circuit Breaker)
        if cls._state["circuit_breaker_tripped"]:
            # في حالة الإغلاق، نسمح فقط بأوامر الخروج (EXIT) أو الإغلاق (CLOSE)
            action = payload.get("action", "").upper()
            if action in ["EXIT", "CLOSE", "REDUCE"]:
                return True
            
            logger.warning(f"🛡️ Iron Dome Blocked '{topic}' (Action: {action}): System is Halted.")
            return False

        # 4. فحص الأخبار (فقط عند محاولة الدخول الجديد)
        action = payload.get("action", "").upper()
        if cls._state["is_news_impact_high"] and action in ["BUY", "SELL", "LONG", "SHORT"]:
            logger.warning(f"🛡️ Iron Dome Blocked '{action}': High Impact News detected.")
            return False

        return True

    @classmethod
    def get_status(cls) -> Dict[str, Any]:
        return cls._state
