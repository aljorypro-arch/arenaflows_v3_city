import asyncio
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

class Strategy_Judge3_Trend_Follower(BaseAgent):
    """
    📈 Judge3: Reliable Trend Follower
    متابع الاتجاه الموثوق - بسيط وفعال
    
    الشروط:
    - trend == "BULLISH" (اتجاه صاعد)
    - reliability == "HIGH" (موثوقية عالية)
    - momentum == "STRONG" (يفضل - ليس إجباري)
    
    الدقة المتوقعة: 75%+
    الصفقات المتوقعة: كثيرة (10+ في bull run)
    """
    
    async def setup(self):
        self.sovereign = SwingMACD_Sovereign()
        self.required_timeframes = ['15m']
        self.logger.info(f'[Judge3_Trend_Follower] 📈 جاهز - متابعة الاتجاه الموثوق.')

    async def get_verdict(self, symbol=None, my_pos=None, **kwargs):
        """الحكم: اتجاه موثوق = دخول"""
        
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
        
        # --- يشهد الحكم: صاعد موثوق ---
        if market_context.trend == "BULLISH" and market_context.reliability == "HIGH":
            
            # ثقة أساسية
            base_conf = 0.75
            
            # تعزيز بالزخم القوي
            if market_context.momentum == "STRONG":
                base_conf = 0.85
                self.logger.info(f"[{symbol}] 💪 Strong momentum detected! Confidence boosted.")
            
            # تعزيز بالثقة العالية
            if market_context.confidence >= 0.7:
                base_conf = min(base_conf + 0.05, 0.9)
            
            self.logger.info(
                f"[{symbol}] 📈 BULLISH TREND CONFIRMED!\n"
                f"   - Trend: {market_context.trend}\n"
                f"   - Reliability: {market_context.reliability}\n"
                f"   - Momentum: {market_context.momentum}\n"
                f"   - Confidence: {market_context.confidence:.2f}\n"
                f"   - Final: {base_conf:.2f}"
            )
            
            return await self._format_verdict({
                "action": "BUY",
                "reason": f"Reliable BULLISH Trend (Momentum={market_context.momentum})",
                "confidence": base_conf
            })
        
        # --- حكم هبوطي موثوق ---
        if market_context.trend == "BEARISH" and market_context.reliability == "HIGH":
            
            base_conf = 0.75
            if market_context.momentum == "STRONG":
                base_conf = 0.85
            if market_context.confidence >= 0.7:
                base_conf = min(base_conf + 0.05, 0.9)
            
            self.logger.info(
                f"[{symbol}] 📉 BEARISH TREND CONFIRMED!\n"
                f"   - Reliability: {market_context.reliability}\n" 
                f"   - Momentum: {market_context.momentum}"
            )
            
            return await self._format_verdict({
                "action": "SELL",
                "reason": f"Reliable BEARISH Trend (Momentum={market_context.momentum})",
                "confidence": base_conf
            })
        
        return await self._format_verdict({
            "action": "HOLD", 
            "reason": f"Trend={market_context.trend}, Reliability={market_context.reliability}"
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
