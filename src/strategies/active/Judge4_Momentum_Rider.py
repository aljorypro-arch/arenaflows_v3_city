import asyncio
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

class Strategy_Judge4_Momentum_Rider(BaseAgent):
    """
    ⚡ Judge4: Momentum Rider
    راكب الزخم - يدخل فقط في الزخم القوي
    
    الشروط:
    - momentum == "STRONG" (زخم قوي)
    - market_intent == "TREND_CONTINUATION" (استمرار اتجاه)
    - confidence >= 0.65
    
    الدقة المتوقعة: 80%+
    الصفقات المتوقعة: متوسطة (5-8 في bull run)
    """
    
    async def setup(self):
        self.sovereign = SwingMACD_Sovereign()
        self.required_timeframes = ['15m']
        self.logger.info(f'[Judge4_Momentum_Rider] ⚡ جاهز - ركوب الزخم القوي.')

    async def get_verdict(self, symbol=None, my_pos=None, **kwargs):
        """الحكم: زخم قوي + استمرار اتجاه"""
        
        # 🛑 لا تدخل إذا كنا في صفقة
        position = my_pos or kwargs.get('position', {})
        if position and position.get('side') != "NONE":
            return await self._format_verdict({"action": "HOLD", "reason": "Already in position"})
        
        # --- 👑 SOVEREIGN ENGINE ---
        df = self.get_df()
        results = self.sovereign.calculate(
            df, 
            include_waves=False,
            include_divergence=False,
            output_format='dataclass'
        )
        
        market_context = results.get('market_context')
        
        if not market_context:
            return await self._format_verdict({"action": "HOLD", "reason": "No market context"})
        
        # --- ⚡ شرط 1: زخم قوي ---
        if market_context.momentum != "STRONG":
            return await self._format_verdict({
                "action": "HOLD", 
                "reason": f"Weak momentum ({market_context.momentum})"
            })
        
        # --- 🎯 شرط 2: استمرار اتجاه ---
        if market_context.market_intent != "TREND_CONTINUATION":
            return await self._format_verdict({
                "action": "HOLD",
                "reason": f"Not trending (intent={market_context.market_intent})"
            })
        
        # --- 📊 شرط 3: ثقة كافية ---
        if market_context.confidence < 0.65:
            return await self._format_verdict({
                "action": "HOLD",
                "reason": f"Low confidence ({market_context.confidence:.2f})"
            })
        
        # --- ✅ كل الشروط متحققة ---
        
        # تحديد الاتجاه
        if market_context.trend == "BULLISH":
            final_conf = market_context.confidence
            
            # تعزيز إذا reliability عالية
            if market_context.reliability == "HIGH":
                final_conf = min(final_conf + 0.1, 0.95)
            
            self.logger.info(
                f"[{symbol}] ⚡ STRONG BULLISH MOMENTUM!\n"
                f"   - Momentum: {market_context.momentum}\n"
                f"   - Intent: {market_context.market_intent}\n"
                f"   - Confidence: {market_context.confidence:.2f}\n"
                f"   - Reliability: {market_context.reliability}"
            )
            
            return await self._format_verdict({
                "action": "BUY",
                "reason": "Strong Momentum + Trend Continuation",
                "confidence": final_conf
            })
        
        elif market_context.trend == "BEARISH":
            final_conf = market_context.confidence
            
            if market_context.reliability == "HIGH":
                final_conf = min(final_conf + 0.1, 0.95)
            
            self.logger.info(
                f"[{symbol}] ⚡ STRONG BEARISH MOMENTUM!\n"
                f"   - Intent: {market_context.market_intent}\n"
                f"   - Confidence: {market_context.confidence:.2f}"
            )
            
            return await self._format_verdict({
                "action": "SELL",
                "reason": "Strong Bearish Momentum + Trend Continuation",
                "confidence": final_conf
            })
        
        return await self._format_verdict({
            "action": "HOLD",
            "reason": f"No clear trend direction ({market_context.trend})"
        })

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
