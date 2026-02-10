
import logging
import asyncio
import sys
import os
from typing import Dict, Any, Optional, List
from datetime import datetime

# 🏰 استيراد الأساسيات السيادية
from src.core.agent import BaseAgent

# 🛠️ إعداد مسار المكتبة السيادية (SwingMACD Sovereign)
swingmacd_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../libraries/indicators/swingmacd'))
if swingmacd_dir not in sys.path:
    sys.path.append(swingmacd_dir)

try:
    from swingmacd_sovereign import SwingMACD_Sovereign, MarketContext, WaveStructure, Divergence
except ImportError:
    # محاولة استيراد بديلة في حال كان المسار مختلفاً أثناء التشغيل
    try:
        from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign, MarketContext
    except ImportError as e:
        print(f"❌ CRITICAL ERROR: Could not import SwingMACD_Sovereign. Check paths. {e}")

class Judge_Sovereign_Swing(BaseAgent):
    """
    ⚖️ Judge Sovereign Swing (The Scientific Judge)
    
    عقيدة التداول:
    يعتمد هذا القاضي على الاستنباط العلمي البحت من مخرجات محرك SwingMACD_Sovereign.
    لا يستخدم أي مؤشرات خارجية أخرى.
    
    الخوارزمية السيادية:
    1. الإطار الاستراتيجي (15 دقيقة): تحديد الاتجاه والنوايا (Trend & Intent).
    2. الإطار التكتيكي (5 دقائق): تحديد الدخول عبر الزخم والانفراجات (Momentum & Divergence).
    3. الفيتو (Veto): إلغاء الصفقات في حال وجود مصائد (Traps).
    
    Timeframes: 15m (Strategic), 5m (Tactical)
    """

    async def setup(self):
        """
        تهيئة القاضي والمحرك السيادي.
        """
        self.logger.info(f"⚖️ {self.name}: Initializing Sovereign Swing Engine...")
        
        # تعريف الفريمات المطلوبة
        self.required_timeframes = ['15m', '5m']
        
        # تهيئة المحرك السيادي
        self.engine = SwingMACD_Sovereign(
            fast=12, 
            slow=26, 
            signal=9,
            divergence_lookback=3
        )
        
        self.logger.info(f"✅ {self.name}: Ready to dispense justice.")

    async def get_verdict(self, symbol: str, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        """
        إصدار الحكم بناءً على الخوارزمية السيادية.
        """
        try:
            # 1. جلب البيانات
            # BaseAgent stores the primary timeframe data in self.ohlcv_data
            # NOTE: BaseAgent.get_df() does not accept arguments. It returns the data stream subscribed to.
            # In Flashback V5, this is the 15m Replay Stream.
            df_primary = self.get_df()
            
            if df_primary is None or df_primary.empty:
                return {
                    'direction': 'WAIT',
                    'confidence': 0.0,
                    'comment': 'Insufficient data.'
                }

            if len(df_primary) < 50:
                 return {
                    'direction': 'WAIT',
                    'confidence': 0.0,
                    'comment': f'Initializing... ({len(df_primary)}/50)'
                }

            # For Flashback compatibility (Single Stream 15m), we use the same data for both.
            # Real 5m tactics will be approximated by 15m for this test.
            df_15m = df_primary
            df_5m = df_primary 

            # 2. تشغيل المحرك السيادي على الإطارين
            # نطلب المخرجات الكاملة (dataclass) للوصول للسياق والموجات
            results_15m = self.engine.calculate(
                df_15m, 
                output_format='dataclass', 
                include_waves=True
            ) # type: Dict
            
            results_5m = self.engine.calculate(
                df_5m, 
                output_format='dataclass', 
                include_waves=True,
                include_divergence=True
            ) # type: Dict
            
            # استخراج السياق والسجلات
            candles_15m = results_15m['candles']
            context_15m = results_15m['market_context'] # type: MarketContext
            
            candles_5m = results_5m['candles']
            context_5m = results_5m['market_context'] # type: MarketContext
            divergences_5m = results_5m['divergences'] # type: List[Divergence]
            waves_5m = results_5m['waves'] # type: List[WaveStructure]

            if not context_15m or not context_5m:
                 return {
                    'direction': 'WAIT',
                    'confidence': 0.0,
                    'comment': 'Market context unclear.'
                }

            # 3. استنباط القرار (The Synthesis)
            verdict = self._synthesize_decision(
                context_15m, 
                context_5m, 
                divergences_5m, 
                waves_5m
            )
            
            return verdict

        except Exception as e:
            self.logger.error(f"❌ {self.name} Error: {e}", exc_info=True)
            return {
                'direction': 'WAIT',
                'confidence': 0.0,
                'comment': f'Judicial Error: {str(e)}'
            }

    def _synthesize_decision(
        self,
        ctx_15m: MarketContext,
        ctx_5m: MarketContext,
        div_5m: List[Divergence],
        waves_5m: List[WaveStructure]
    ) -> Dict[str, Any]:
        """
        🧠 العقل المدبر: دمج المعطيات لإصدار الحكم.
        """
        
        direction = 'WAIT'
        confidence = 0.0
        comment = "Analysis complete."
        stop_loss = None
        
        # ---------------------------------------------------------
        # الحالة أ: ركوب الاتجاه (Trend Following)
        # ---------------------------------------------------------
        # الشرط 1: الإطار الكبير (15m) في موجة دافعة قوية
        is_15m_bullish_impulse = (
            ctx_15m.trend == "BULLISH" and 
            ctx_15m.wave == "IMPULSE" and 
            ctx_15m.momentum == "STRONG"
        )
        
        is_15m_bearish_impulse = (
            ctx_15m.trend == "BEARISH" and 
            ctx_15m.wave == "IMPULSE" and 
            ctx_15m.momentum == "STRONG"
        )
        
        # ---------------------------------------------------------
        # الحالة ب: صيد التصحيحات (Dip Buying)
        # ---------------------------------------------------------
        # الشرط 1: الإطار الكبير (15m) في تصحيح ولكن الاتجاه العام سليم
        is_15m_bullish_correction = (
            ctx_15m.trend == "BULLISH" and
            ctx_15m.wave == "CORRECTION" and
            ctx_15m.momentum == "WEAK"
        )
        
         # ---------------------------------------------------------
        # التنفيذ التكتيكي (5m)
        # ---------------------------------------------------------
        
        # 🟢 سيناريو الشراء (LONG)
        if is_15m_bullish_impulse:
            # نحن في ترند قوي، نبحث عن دخول مع الزخم أو استمرار
            if ctx_5m.trend == "BULLISH" and ctx_5m.momentum == "STRONG":
                direction = 'BUY'
                confidence = 85.0
                comment = "🚀 TREND FOLLOW: 15m Impulse + 5m Momentum"
            
            # وجود انفراج خفي يدعم الاستمرار
            hidden_bull_div = next((d for d in div_5m if d.divergence_type == "HIDDEN_BULLISH"), None)
            if hidden_bull_div:
                direction = 'BUY'
                confidence = 90.0
                comment = f"🚀 TREND FOLLOW: Hidden Divergence (Conf: {hidden_bull_div.confidence:.2f})"

        elif is_15m_bullish_correction:
            # نحن في تصحيح، نبحث عن قاع (الانعكاس للصعود)
            # نحتاج انفراج إيجابي عادي على 5 دقائق يؤكد نهاية التصحيح
            regular_bull_div = next((d for d in div_5m if d.divergence_type == "REGULAR_BULLISH"), None)
            
            if regular_bull_div:
                direction = 'BUY'
                confidence = 80.0
                comment = f"🛡️ DIP BUY: 15m Correction Ends + 5m Div (Conf: {regular_bull_div.confidence:.2f})"
        
        # 🔴 سيناريو البيع (SHORT) - (عكس المنطق تماماً)
        elif is_15m_bearish_impulse:
             if ctx_5m.trend == "BEARISH" and ctx_5m.momentum == "STRONG":
                direction = 'SELL'
                confidence = 85.0
                comment = "📉 TREND FOLLOW: 15m Bearish Impulse + 5m Momentum"
             
             hidden_bear_div = next((d for d in div_5m if d.divergence_type == "HIDDEN_BEARISH"), None)
             if hidden_bear_div:
                direction = 'SELL'
                confidence = 90.0
                comment = f"📉 TREND FOLLOW: Hidden Bearish Divergence (Conf: {hidden_bear_div.confidence:.2f})"

        # ---------------------------------------------------------
        # الفيتو: كشف المصائد (Trap Check)
        # ---------------------------------------------------------
        # التحقق من آخر موجة في 5 دقائق
        if waves_5m:
            last_wave = waves_5m[-1]
            if last_wave.is_trap_candidate:
                # إذا كانت مصيدة ثيران (Bull Trap) ونحن نريد الشراء -> إلغاء
                if direction == 'BUY' and last_wave.wave_type == 'IMPULSE' and last_wave.histogram_sum > 0: 
                     # ملاحظة: منطق المصيدة في swingmacd_sovereign يحدد trap candidate
                     # Bull Trap عادة تكون موجة صعود ضعيفة (Impulse) بعد هبوط قوي
                     logger.warning(f"⚠️ {self.name}: Bull Trap Detected on 5m. Aborting BUY.")
                     direction = 'WAIT'
                     confidence = 0.0
                     comment = "⚠️ ABORT: Bull Trap Detected"
                
                # إذا كانت مصيدة دببة (Bear Trap) ونحن نريد البيع -> إلغاء
                if direction == 'SELL' and last_wave.wave_type == 'CORRECTION': # منطق تقريبي based on lib
                     logger.warning(f"⚠️ {self.name}: Bear Trap Detected on 5m. Aborting SELL.")
                     direction = 'WAIT'
                     confidence = 0.0
                     comment = "⚠️ ABORT: Bear Trap Detected"

        return {
            'direction': direction,
            'confidence': confidence,
            'comment': comment,
            'stop_loss': None, # يمكن حسابه هنا لو أردنا
            'take_profit': None
        }

