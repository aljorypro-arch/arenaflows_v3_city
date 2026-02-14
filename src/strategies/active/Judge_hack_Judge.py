import asyncio
import pandas as pd
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

class Strategy_Judge_hack_Judge(BaseAgent):
    """
    🎯 Judge_hack_Judge: Trend Reversal Hunter (Simplified)
    صياد الانعكاسات - النسخة المبسطة
    
    استراتيجية عدوانية تصطاد انعكاسات الاتجاه على 15m:
    
    📈 ENTRY (LONG):
    - 15m: trend تحول من BEARISH → BULLISH (انعكاس!)
    - تأكيد: confidence >= 0.65
    
    🚪 EXIT:
    - 15m: trend تحول من BULLISH → BEARISH
    
    الدقة المتوقعة: 75-85%
    الصفقات المتوقعة: متوسطة-كثيرة
    """
    
    def __init__(self, name, bus):
        super().__init__(name, bus)
        self.prev_trend = None  # لتتبع الاتجاه السابق
    
    async def setup(self):
        self.sovereign = SwingMACD_Sovereign()
        self.required_timeframes = ['15m']
        self.logger.info(f'[Judge_hack_Judge] 🎯 جاهز - Trend Reversal Hunter (15m only).')

    async def get_verdict(self, symbol=None, my_pos=None, **kwargs):
        """الحكم: اصطياد الانعكاسات على 15m"""
        
        position = my_pos or kwargs.get('position', {})
        current_side = position.get('side', 'NONE') if position else 'NONE'
        
        # --- 📊 جلب البيانات ---
        df = self.get_df()
        
        # --- 👑 تحليل 15m ---
        results = self.sovereign.calculate(df, output_format='dataclass')
        context = results.get('market_context')
        
        if not context:
            return await self._format_verdict({"action": "HOLD", "reason": "No market context"})
        
        current_trend = context.trend
        confidence = context.confidence
        
        self.logger.info(
            f"[{symbol}] 🔍 Analysis:\n"
            f"   - Current Trend: {current_trend}\n"
            f"   - Previous Trend: {self.prev_trend}\n"
            f"   - Confidence: {confidence:.2f}"
        )
        
        # --- 🚪 EXIT LOGIC FIRST ---
        if current_side == "LONG":
            # Exit if trend turned BEARISH
            if current_trend == "BEARISH":
                self.logger.info(
                    f"[{symbol}] 🚪 EXIT SIGNAL!\n"
                    f"   - Trend reversed to BEARISH\n"
                    f"   - Closing LONG position"
                )
                
                self.prev_trend = current_trend
                
                return await self._format_verdict({
                    "action": "SELL",
                    "reason": "Exit: Trend reversed to BEARISH",
                    "confidence": 0.80
                })
            else:
                # Hold position
                self.prev_trend = current_trend
                return await self._format_verdict({
                    "action": "HOLD",
                    "reason": f"Holding (trend={current_trend})"
                })
        
        # --- 📈 ENTRY LOGIC ---
        if current_side == "NONE":
            
            # شرط: انعكاس من BEARISH إلى BULLISH
            reversal = (
                self.prev_trend == "BEARISH" and 
                current_trend == "BULLISH"
            )
            
            if reversal and confidence >= 0.65:
                
                # حساب الثقة
                base_conf = confidence
                
                # تعزيز بالموثوقية
                if context.reliability == "HIGH":
                    base_conf = min(base_conf + 0.1, 0.95)
                    self.logger.info(f"[{symbol}] ✅ High reliability! Confidence boosted.")
                
                # تعزيز بالزخم القوي
                if context.momentum == "STRONG":
                    base_conf = min(base_conf + 0.05, 0.95)
                    self.logger.info(f"[{symbol}] 💪 Strong momentum! Confidence boosted.")
                
                self.logger.info(
                    f"[{symbol}] 🎯 REVERSAL ENTRY DETECTED!\n"
                    f"   - Trend: {self.prev_trend} → {current_trend} ✅\n"
                    f"   - Confidence: {base_conf:.2f}\n"
                    f"   - Reliability: {context.reliability}\n"
                    f"   - Momentum: {context.momentum}"
                )
                
                self.prev_trend = current_trend
                
                return await self._format_verdict({
                    "action": "BUY",
                    "reason": f"Reversal ({self.prev_trend}→{current_trend}, conf={base_conf:.2f})",
                    "confidence": base_conf
                })
        
        # --- تحديث الاتجاه السابق ---
        self.prev_trend = current_trend
        
        return await self._format_verdict({
            "action": "HOLD",
            "reason": f"Waiting for reversal (prev={self.prev_trend}, curr={current_trend})"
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
