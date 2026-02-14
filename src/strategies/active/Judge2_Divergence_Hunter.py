import asyncio
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

class Strategy_Judge2_Divergence_Hunter(BaseAgent):
    """
    🔍 Judge2: Divergence Hunter
    صياد التباعدات - متخصص في إشارات الانعكاس
    
    الشروط:
    - divergence_type == "REGULAR_BULLISH" (تباعد صعودي عادي)
    - confidence >= 0.75 (ثقة عالية في التباعد)
    - يفضل: trend == "BEARISH" (انعكاس من هبوط)
    
    الدقة المتوقعة: 80%+
    الصفقات المتوقعة: متوسطة (3-5 في bull run)
    """
    
    async def setup(self):
        self.sovereign = SwingMACD_Sovereign()
        self.required_timeframes = ['15m']
        self.logger.info(f'[Judge2_Divergence_Hunter] 🔍 جاهز - صيد التباعدات.')

    async def get_verdict(self, symbol=None, my_pos=None, **kwargs):
        """الحكم: تباعدات قوية فقط"""
        
        # 🛑 لا تدخل إذا كنا في صفقة
        position = my_pos or kwargs.get('position', {})
        if position and position.get('side') != "NONE":
            return await self._format_verdict({"action": "HOLD", "reason": "Already in position"})
        
        # --- 👑 SOVEREIGN ENGINE ---
        df = self.get_df()
        results = self.sovereign.calculate(
            df, 
            include_waves=False,  # لا نحتاج موجات
            include_divergence=True,  # ✅ التباعدات هي الأساس
            output_format='dataclass'
        )
        
        market_context = results.get('market_context')
        divergences = results.get('divergences', [])
        
        if not divergences:
            return await self._format_verdict({"action": "HOLD", "reason": "No divergences"})
        
        # --- 🔍 فحص التباعدات ---
        for div in reversed(divergences):  # الأحدث أولاً
            
            # شرط 1: تباعد صعودي عادي (انعكاس)
            if "REGULAR_BULLISH" not in div.divergence_type:
                continue
            
            # شرط 2: ثقة عالية
            if div.confidence < 0.75:
                continue
            
            # ✅ وجدنا تباعد قوي!
            self.logger.info(
                f"[{symbol}] 🔍 DIVERGENCE DETECTED!\n"
                f"   - Type: {div.divergence_type}\n"
                f"   - Confidence: {div.confidence:.2f}\n"
                f"   - Description: {div.description}\n"
                f"   - Trend: {market_context.trend if market_context else 'N/A'}"
            )
            
            # تعزيز الثقة إذا كان الاتجاه هابط (انعكاس حقيقي)
            final_conf = div.confidence
            if market_context and market_context.trend == "BEARISH":
                final_conf = min(div.confidence + 0.1, 0.95)
                self.logger.info(f"[{symbol}] 🔥 Reversal from BEARISH trend! Confidence boosted to {final_conf:.2f}")
            
            return await self._format_verdict({
                "action": "BUY",
                "reason": f"Strong Bullish Divergence ({div.divergence_type})",
                "confidence": final_conf
            })
        
        # فحص تباعدات هبوطية (للبيع)
        for div in reversed(divergences):
            if "REGULAR_BEARISH" not in div.divergence_type:
                continue
            
            if div.confidence < 0.75:
                continue
            
            self.logger.info(
                f"[{symbol}] 🔍 BEARISH DIVERGENCE DETECTED!\n"
                f"   - Type: {div.divergence_type}\n"
                f"   - Confidence: {div.confidence:.2f}"
            )
            
            final_conf = div.confidence
            if market_context and market_context.trend == "BULLISH":
                final_conf = min(div.confidence + 0.1, 0.95)
            
            return await self._format_verdict({
                "action": "SELL",
                "reason": f"Strong Bearish Divergence ({div.divergence_type})",
                "confidence": final_conf
            })
        
        return await self._format_verdict({"action": "HOLD", "reason": "No strong divergences"})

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
