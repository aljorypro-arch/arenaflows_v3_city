from types import SimpleNamespace

class BankInterface:
    """واجهة المصرف المركزي لإدارة السيولة."""
    async def get_allocation(self, agent_name: str) -> float:
        # افتراضي: توزيع متساوي للرصيد
        return 0.33 

    async def update_performance(self, agent_name: str, profit_loss: float):
        # تحديث سجل أداء الوكيل مالياً
        pass

    async def get_performance(self, agent_name: str):
        """جلب أداء الوكيل."""
        return SimpleNamespace(profit_pct=10.0, drawdown=2.0)

    async def set_allocation(self, agent_name: str, amount: float):
        pass

    async def total_equity(self) -> float:
        return 100000.0

class ContextInterface:
    """واجهة بروفيسور السياق لتقديم التقارير الشاملة."""
    async def get_briefing(self) -> str:
        return "Market is in Equilibrium. Volatility Normal. Liquidity High."
        
    async def liquidity_depth(self) -> float:
        return 1000000.0

    async def get_position(self, symbol: str) -> SimpleNamespace:
        """محاكاة المركز الحالي للرمز."""
        # في النظام الحقيقي، هذا يتصل بمنصة التداول
        # هنا سنعيد مركزاً وهمياً للاختبار
        if symbol == "BTCUSDT":
            # محاكاة مركز شراء مفتوح (للاختبار)
            # return SimpleNamespace(type="LONG", size=0.5, entry_price=40000.0)
            pass
        return SimpleNamespace(type="FLAT", size=0.0, entry_price=0.0)

class AuditorInterface:
    """واجهة المحقق الجنائي للتدقيق القضائي."""
    async def analyze_loss(self, trade_id: str) -> dict:
        return {"culprit": "Market Volatility", "is_logical_error": False}

    def revoke_license(self, agent_name: str):
        # سحب رخصة التداول من الوكيل
        pass

    async def get_last_closed(self):
        return SimpleNamespace(pnl=100.0, id="trade_1", agent_name="MockAgent")

class WaveInterface:
    """واجهة التواصل مع قاضي الموجات."""
    # ذاكرة مشتركة بسيطة (Blackboard) لتخزين آخر شهادة
    _shared_state = {
        "bias": "NEUTRAL",
        "confidence": 0.5,
        "wave": "Unknown"
    }
    
    @classmethod
    def update_state(cls, bias, confidence, wave):
        cls._shared_state["bias"] = bias
        cls._shared_state["confidence"] = confidence
        cls._shared_state["wave"] = wave
        
    async def get_bias(self) -> str:
        return self._shared_state["bias"]
        
    async def get_confidence(self) -> float:
        return self._shared_state["confidence"]
        
    async def get_wave_count(self) -> str:
        return self._shared_state["wave"]

    # --- Methods required by Unicorn / ArenaScript ---
    async def mss(self) -> str:
        """Market Structure Shift check."""
        return self._shared_state.get("mss", "NEUTRAL")

    async def bias(self, timeframe: str = "1h") -> str:
        """Get directional bias for a timeframe."""
        # For prototype, ignore timeframe or map to shared bias
        return self._shared_state.get("bias", "NEUTRAL")

    async def fvg(self, direction: str) -> int:
        """Check for Fair Value Gaps."""
        # Return count of active FVGs?
        # Default to 0 (no gap)
        key = f"fvg_{direction.lower()}"
        return self._shared_state.get(key, 0)
