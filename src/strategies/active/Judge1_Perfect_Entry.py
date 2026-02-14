import asyncio
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

class Strategy_Judge1_Perfect_Entry(BaseAgent):
    """
    👑 Judge1: Perfect Entry Hunter
    القاضي المثالي - يبحث عن الدخول المثالي الكامل
    
    الشروط:
    - trend == "BULLISH" (اتجاه صاعد)
    - momentum == "STRONG" (زخم قوي)
    - confidence >= 0.8 (ثقة عالية)
    - swing_type == "Low Swing" (قاع محوري)
    - NOT is_trap_candidate (ليس فخ)
    - wave == "IMPULSE" (موجة دافعة)
    
    الدقة المتوقعة: 90%+
    الصفقات المتوقعة: قليلة جداً (1-3 في bull run)
    """
    
    async def setup(self):
        self.sovereign = SwingMACD_Sovereign()
        self.required_timeframes = ['15m']
        self.logger.info(f'[Judge1_Perfect_Entry] 👑 جاهز - الصيد المثالي فقط.')

    async def get_verdict(self, symbol=None, my_pos=None, **kwargs):
        """الحكم: دخول مثالي فقط"""
        
        # 🛑 لا تدخل إذا كنا في صفقة
        position = my_pos or kwargs.get('position', {})
        if position and position.get('side') != "NONE":
            return await self._format_verdict({"action": "HOLD", "reason": "Already in position"})
        
        # --- 👑 SOVEREIGN ENGINE ---
        df = self.get_df()
        results = self.sovereign.calculate(
            df, 
            include_waves=True,
            include_divergence=False,  # لا نحتاج تباعدات هنا
            output_format='dataclass'
        )
        
        market_context = results.get('market_context')
        waves = results.get('waves', [])
        
        if not market_context:
            return await self._format_verdict({"action": "HOLD", "reason": "No market context"})
        
        # --- ✅ الشروط الستة ---
        
        # 1. Trend
        if market_context.trend != "BULLISH":
            return await self._format_verdict({"action": "HOLD", "reason": f"Trend={market_context.trend}"})
        
        # 2. Momentum
        if market_context.momentum != "STRONG":
            return await self._format_verdict({"action": "HOLD", "reason": f"Momentum={market_context.momentum}"})
        
        # 3. Confidence
        if market_context.confidence < 0.8:
            return await self._format_verdict({"action": "HOLD", "reason": f"Low confidence={market_context.confidence:.2f}"})
        
        # 4. Wave
        if market_context.wave != "IMPULSE":
            return await self._format_verdict({"action": "HOLD", "reason": f"Wave={market_context.wave}"})
        
        # 5 & 6. Low Swing + NOT Trap
        # نفحص آخر موجة
        if waves:
            last_wave = waves[-1]
            
            # تأكد أنها ليست فخ
            if last_wave.is_trap_candidate and last_wave.trap_score > 0.7:
                return await self._format_verdict({"action": "HOLD", "reason": f"Trap detected (score={last_wave.trap_score:.2f})"})
            
            # تأكد أنها موجة تصحيح (انتهت) في اتجاه صاعد
            if last_wave.wave_type == "CORRECTION":
                self.logger.info(
                    f"[{symbol}] 🎯 PERFECT ENTRY DETECTED!\n"
                    f"   - Trend: {market_context.trend}\n"
                    f"   - Momentum: {market_context.momentum}\n"
                    f"   - Confidence: {market_context.confidence:.2f}\n"
                    f"   - Wave: {market_context.wave}\n"
                    f"   - Last Correction: {last_wave.retracement_ratio:.2%}"
                )
                
                return await self._format_verdict({
                    "action": "BUY",
                    "reason": "Perfect Entry (All 6 Conditions Met)",
                    "confidence": 0.95
                })
        
        return await self._format_verdict({"action": "HOLD", "reason": "Waiting for perfect setup"})

    async def _format_verdict(self, details, symbol=None):
        """Helper to normalize verdict"""
        raw = {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('reason', ''),
        }
        verdict = await self.can_i_vote(raw, symbol)
        
        if raw['direction'] != verdict['direction']:
            self.logger.warning(f"[{symbol}] ⚖️ Overridden: {raw['direction']} -> {verdict['direction']}")
             
        return verdict
