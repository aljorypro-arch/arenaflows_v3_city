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
        self.last_reversal_direction = None  # 🛡️ تتبع آخر اتجاه تم التبليغ عنه صعوداً/هبوطاً
        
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
            # ✅ FIX: SwingMACD_Vector.محرك calculate() يُرجع list من dicts ليس dict['swings']
            results = self.swing_engine.calculate(df)

            if not results or not isinstance(results, list):
                logger.debug("⚠️ SwingMACD_Vector returned empty list")
                return events

            # ✅ تحويل النتائج للبحث عن swing points
            high_swings = []
            low_swings  = []

            for i, rec in enumerate(results):
                st = rec.get('swing_type')
                if st == "High Swing":
                    high_swings.append({
                        'index': i,
                        'price': rec.get('price_at_swing') or rec.get('high', 0),
                        'bars_ago': len(results) - 1 - i
                    })
                elif st == "Low Swing":
                    low_swings.append({
                        'index': i,
                        'price': rec.get('price_at_swing') or rec.get('low', 0),
                        'bars_ago': len(results) - 1 - i
                    })

            # ✅ Swing High جديد
            if high_swings:
                latest_high = high_swings[-1]
                latest_high_index = latest_high['index']

                if self.last_swing_high_index is None or latest_high_index > self.last_swing_high_index:
                    self.last_swing_high_index = latest_high_index

                    event = CourtEvent(
                        event_type=EventType.SWING_HIGH_FORMED,
                        symbol=self.symbol,
                        timestamp=current_time,
                        price=float(latest_high['price']),
                        metadata={
                            "swing_index": latest_high_index,
                            "bars_ago": latest_high['bars_ago'],
                            "detector": "SwingEventDetector"
                        },
                        detector_name="SwingEventDetector",
                        priority=2
                    )
                    events.append(event)
                    logger.info(f"🔺 Swing High formed @ {event.price:.2f} (index={latest_high_index}, bars_ago={latest_high['bars_ago']})")

            # ✅ Swing Low جديد
            if low_swings:
                latest_low = low_swings[-1]
                latest_low_index = latest_low['index']

                if self.last_swing_low_index is None or latest_low_index > self.last_swing_low_index:
                    self.last_swing_low_index = latest_low_index

                    event = CourtEvent(
                        event_type=EventType.SWING_LOW_FORMED,
                        symbol=self.symbol,
                        timestamp=current_time,
                        price=float(latest_low['price']),
                        metadata={
                            "swing_index": latest_low_index,
                            "bars_ago": latest_low['bars_ago'],
                            "detector": "SwingEventDetector"
                        },
                        detector_name="SwingEventDetector",
                        priority=2
                    )
                    events.append(event)
                    logger.info(f"🔻 Swing Low formed @ {event.price:.2f} (index={latest_low_index}, bars_ago={latest_low['bars_ago']})")

            # ✅ Reversal كشف الانعكاس
            if len(high_swings) >= 2 and len(low_swings) >= 2:
                rev = self._detect_reversal_v2(high_swings[-2:], low_swings[-2:], current_time, current_price)
                if rev:
                    events.append(rev)

        except Exception as e:
            logger.error(f"❌ Error detecting swing events: {e}")
            import traceback
            traceback.print_exc()

        # 🔍 تقرير الكشف (Detection Report)
        if events:
            logger.info(
                f"🔍 [DETECTOR @ {current_time.strftime('%H:%M')}] "
                f"رُصد {len(events)} حدث(أحداث) جديدة من {len(df)} شمعة | "
                f"الأنواع: {[e.event_type.value for e in events]}"
            )
        else:
            logger.debug(
                f"🔍 [DETECTOR @ {current_time.strftime('%H:%M')}] "
                f"لم يُرصد أي هيكل جديد من آخر {len(df)} شمعة."
            )

        return events
    def _detect_reversal_v2(
        self,
        last_two_highs: List[Dict],
        last_two_lows: List[Dict],
        current_time: datetime,
        current_price: float
    ) -> Optional[CourtEvent]:
        """
        كشف انعكاس الاتجاه (Swing Reversal) باستخدام القوائم (v2).
        
        Args:
            last_two_highs: قائمة بآخر قمتين
            last_two_lows: قائمة بآخر قاعين
            current_time: الوقت الحالي
            current_price: السعر الحالي
            
        Returns:
            حدث انعكاس إذا وُجد
        """
        try:
            if len(last_two_highs) != 2 or len(last_two_lows) != 2:
                return None
                
            high1, high2 = last_two_highs[0]['price'], last_two_highs[1]['price']
            low1, low2 = last_two_lows[0]['price'], last_two_lows[1]['price']
            
            # كشف Higher High + Higher Low (انعكاس صعودي)
            if high2 > high1 and low2 > low1:
                if self.last_reversal_direction == "BULLISH":
                    return None
                
                self.last_reversal_direction = "BULLISH"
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
            if low2 < low1 and high2 < high1:
                if self.last_reversal_direction == "BEARISH":
                    return None
                
                self.last_reversal_direction = "BEARISH"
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
            logger.debug(f"Could not detect reversal v2: {e}")
        
        return None
    
    def reset(self):
        """إعادة تعيين الحالة."""
        self.last_swing_high_index = None
        self.last_swing_low_index = None
        self.last_reversal_direction = None
        logger.info("🔄 SwingEventDetector reset")
