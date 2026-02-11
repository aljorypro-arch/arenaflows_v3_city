"""
🔍 Swing Event Detector
========================

كاشف الأحداث البنيوية (Swing High/Low Formation).
يراقب SwingMACD ويصدر أحداث عند تشكل قمم/قيعان جديدة.
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
import numpy as np

from src.court2.event_types import CourtEvent, EventType
from src.libraries.indicators.swingmacd.swingmacd_vector import SwingMACD_Vector

logger = logging.getLogger("ArenaFlows.Intelligence.SwingEventDetector")

class SwingEventDetector:
    """
    🎯 كاشف أحداث Swing Points.
    
    يراقب تشكل القمم والقيعان الجديدة ويصدر أحداثاً عند ظهورها.
    """
    
    def __init__(self, symbol: str = "BTCUSDT"):
        """
        تهيئة الكاشف.
        
        Args:
            symbol: الرمز المراقب
        """
        self.symbol = symbol
        self.swing_engine = SwingMACD_Vector()
        
        # تتبع آخر swing معروف
        self.last_swing_high_index = None
        self.last_swing_low_index = None
        
        logger.info(f"🔍 SwingEventDetector initialized for {symbol}")
    
    def detect_events(
        self, 
        df: Any,  # pandas DataFrame
        current_price: float,
        current_time: datetime
    ) -> List[CourtEvent]:
        """
        كشف الأحداث من البيانات الحالية.
        
        Args:
            df: DataFrame يحتوي على OHLCV
            current_price: السعر الحالي
            current_time: الوقت الحالي
            
        Returns:
            قائمة بالأحداث المكتشفة
        """
        events = []
        
        try:
            # تشغيل محرك Swing
            swing_result = self.swing_engine.calculate(df)
            
            if not swing_result or 'swings' not in swing_result:
                return events
            
            swings = swing_result['swings']
            if swings is None or len(swings) == 0:
                return events
            
            # البحث عن آخر swing high
            swing_highs = swings[swings['type'] == 1]  # 1 = High
            if len(swing_highs) > 0:
                latest_high = swing_highs.iloc[-1]
                latest_high_index = latest_high['index']
                
                # التحقق من أنه swing جديد
                if self.last_swing_high_index is None or latest_high_index > self.last_swing_high_index:
                    self.last_swing_high_index = latest_high_index
                    
                    # إصدار حدث
                    event = CourtEvent(
                        event_type=EventType.SWING_HIGH_FORMED,
                        symbol=self.symbol,
                        timestamp=current_time,
                        price=float(latest_high['price']),
                        metadata={
                            "swing_index": int(latest_high_index),
                            "bars_ago": int(latest_high.get('bars_ago', 0)),
                            "previous_low_price": float(latest_high.get('previous_opposite_price', 0)),
                            "detector": "SwingEventDetector"
                        },
                        detector_name="SwingEventDetector",
                        priority=2  # مهم
                    )
                    
                    events.append(event)
                    logger.info(f"🔺 Swing High formed at {event.price:.2f} (index={latest_high_index})")
            
            # البحث عن آخر swing low
            swing_lows = swings[swings['type'] == -1]  # -1 = Low
            if len(swing_lows) > 0:
                latest_low = swing_lows.iloc[-1]
                latest_low_index = latest_low['index']
                
                # التحقق من أنه swing جديد
                if self.last_swing_low_index is None or latest_low_index > self.last_swing_low_index:
                    self.last_swing_low_index = latest_low_index
                    
                    # إصدار حدث
                    event = CourtEvent(
                        event_type=EventType.SWING_LOW_FORMED,
                        symbol=self.symbol,
                        timestamp=current_time,
                        price=float(latest_low['price']),
                        metadata={
                            "swing_index": int(latest_low_index),
                            "bars_ago": int(latest_low.get('bars_ago', 0)),
                            "previous_high_price": float(latest_low.get('previous_opposite_price', 0)),
                            "detector": "SwingEventDetector"
                        },
                        detector_name="SwingEventDetector",
                        priority=2  # مهم
                    )
                    
                    events.append(event)
                    logger.info(f"🔻 Swing Low formed at {event.price:.2f} (index={latest_low_index})")
            
            # كشف انعكاسات الاتجاه
            if len(swing_highs) >= 2 and len(swing_lows) >= 2:
                reversal_event = self._detect_reversal(swing_highs, swing_lows, current_time, current_price)
                if reversal_event:
                    events.append(reversal_event)
            
        except Exception as e:
            logger.error(f"❌ Error detecting swing events: {e}")
            import traceback
            traceback.print_exc()
        
        return events
    
    def _detect_reversal(
        self,
        swing_highs: Any,
        swing_lows: Any,
        current_time: datetime,
        current_price: float
    ) -> Optional[CourtEvent]:
        """
        كشف انعكاس الاتجاه (Swing Reversal).
        
        Args:
            swing_highs: DataFrame للقمم
            swing_lows: DataFrame للقيعان
            current_time: الوقت الحالي
            current_price: السعر الحالي
            
        Returns:
            حدث انعكاس إذا وُجد
        """
        try:
            # الحصول على آخر قمتين وآخر قاعين
            last_two_highs = swing_highs.iloc[-2:]['price'].values
            last_two_lows = swing_lows.iloc[-2:]['price'].values
            
            # كشف Higher High + Higher Low (انعكاس صعودي)
            if len(last_two_highs) == 2 and len(last_two_lows) == 2:
                higher_high = last_two_highs[1] > last_two_highs[0]
                higher_low = last_two_lows[1] > last_two_lows[0]
                
                if higher_high and higher_low:
                    return CourtEvent(
                        event_type=EventType.SWING_REVERSAL,
                        symbol=self.symbol,
                        timestamp=current_time,
                        price=current_price,
                        metadata={
                            "direction": "BULLISH",
                            "pattern": "Higher High + Higher Low",
                            "detector": "SwingEventDetector"
                        },
                        detector_name="SwingEventDetector",
                        priority=3  # طارئ
                    )
                
                # كشف Lower Low + Lower High (انعكاس هبوطي)
                lower_low = last_two_lows[1] < last_two_lows[0]
                lower_high = last_two_highs[1] < last_two_highs[0]
                
                if lower_low and lower_high:
                    return CourtEvent(
                        event_type=EventType.SWING_REVERSAL,
                        symbol=self.symbol,
                        timestamp=current_time,
                        price=current_price,
                        metadata={
                            "direction": "BEARISH",
                            "pattern": "Lower Low + Lower High",
                            "detector": "SwingEventDetector"
                        },
                        detector_name="SwingEventDetector",
                        priority=3  # طارئ
                    )
        
        except Exception as e:
            logger.debug(f"Could not detect reversal: {e}")
        
        return None
    
    def reset(self):
        """إعادة تعيين الحالة."""
        self.last_swing_high_index = None
        self.last_swing_low_index = None
        logger.info("🔄 SwingEventDetector reset")
