"""
🧪 Event-Driven Court Demo
===========================

سكريبت تجريبي لاختبار Event-Driven Court System على بيانات تاريخية.
"""

import asyncio
import logging
import sys
import os
from pathlib import Path

# إضافة مسار المشروع
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
sys.path.insert(0, project_root)

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# تهيئة Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("ArenaFlows.Demo.EventCourt")

# استيراد المكونات
from src.intelligence.swing_event_detector import SwingEventDetector
from src.court2.trigger_queue import CourtTriggerQueue
from src.core.candle_monitor import SovereignCandleMonitor
from src.court2.event_types import CourtEvent, EventType
from src.court2.council import CouncilSession
from src.court.judicial_db import JudicialRecorderDB

# استيراد القض اة (مثال)
from src.strategies.active.Judge_TheTrueValue import Judge_TheTrueValue

async def demo_event_driven_court():
    """تشغيل Demo للنظام Event-Driven."""
    
    logger.info("""
╔════════════════════════════════════════════════════════════╗
║   🧪 Event-Driven Court System - DEMO                     ║
║   Testing Event Detection + Trigger Queue + Candle Gate   ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    # 1. تحميل بيانات تاريخية (مع swings واضحة)
    logger.info("📊 Loading historical data...")
    
    # إنشاء بيانات تجريبية مع swings حقيقية
    import numpy as np
    
    dates = pd.date_range(start='2024-01-01', periods=200, freq='15min')
    
    # إنشاء موجات صعود وهبوط واضحة
    base_price = 42000
    prices = []
    for i in range(200):
        # موجة صاعدة ثم هابطة
        cycle = i % 40
        if cycle < 20:
            # صعود
            price = base_price + (cycle * 100) + np.random.randint(-50, 50)
        else:
            # هبوط
            price = base_price + ((40 - cycle) * 100) + np.random.randint(-50, 50)
        prices.append(price)
    
    df = pd.DataFrame({
        'timestamp': dates,
        'open': prices,
        'high': [p + np.random.randint(50, 150) for p in prices],
        'low': [p - np.random.randint(50, 150) for p in prices],
        'close': prices,
        'volume': [1000 + np.random.randint(0, 500) for _ in range(200)]
    })
    df.set_index('timestamp', inplace=True)
    
    logger.info(f"   ✅ Loaded {len(df)} candles with wave patterns")
    
    # 2. تهيئة المكونات
    logger.info("\n🔧 Initializing components...")
    
    event_detector = SwingEventDetector(symbol="BTCUSDT")
    trigger_queue = CourtTriggerQueue(cooldown_minutes=15)
    candle_monitor = SovereignCandleMonitor(timeframe_minutes=15)
    recorder = JudicialRecorderDB()
    
    # إنشاء قاضي تجريبي بسيط
    class MockJudge:
        """قاضي تجريبي للاختبار."""
        def __init__(self):
            self.name = "MockJudge_Demo"
            self.weight = 1.0
        
        async def vote(self, market_data):
            """تصويت عشوائي للتجربة."""
            from src.court2.types import JudgeVote
            import random
            
            decisions = ["BUY", "SELL", "WAIT"]
            decision = random.choice(decisions)
            confidence = random.uniform(0.3, 0.8)
            
            return JudgeVote(
                judge_id=self.name,
                decision=decision,
                confidence=confidence,
                weight=self.weight,
                justification=f"Demo vote: {decision}"
            )
    
    judge = MockJudge()
    
    # إنشاء المحكمة
    council = CouncilSession(
        judges=[judge],
        recorder=recorder
    )
    
    logger.info("   ✅ All components initialized")
    
    # 3. متغيرات التتبع
    total_events = 0
    total_sessions = 0
    events_by_type = {}
    
    # 4. دالة للتعامل مع إغلاق الشمعة
    async def on_candle_close(candle_time: datetime):
        nonlocal total_sessions
        
        logger.info(f"\n🕐 Candle closed at {candle_time}")
        
        # التحقق من وجوب انعقاد المحكمة
        if trigger_queue.should_convene_court(candle_time):
            total_sessions += 1
            
            # الحصول على سبب الانعقاد
            trigger_reason = trigger_queue.get_trigger_reason(candle_time)
            
            logger.info(f"⚖️ Convening court session #{total_sessions}")
            logger.info(f"   Trigger: {trigger_reason}")
            
            # انعقاد المحكمة
            try:
                current_price = df.iloc[-1]['close']
                await council.convene(
                    prices={"BTCUSDT": current_price},
                    trigger_reason=trigger_reason
                )
                
                # تفريغ القائمة
                trigger_queue.clear_queue(candle_time)
                
                logger.info(f"   ✅ Session completed")
            except Exception as e:
                logger.error(f"   ❌ Session failed: {e}")
                import traceback
                traceback.print_exc()
        else:
            logger.info("   ⏭️ No events pending, skipping session")
    
    # تسجيل Callback
    candle_monitor.set_callback(on_candle_close)
    
    # 5. محاكاة التداول
    logger.info("\n🚀 Starting simulation...\n")
    
    for idx in range(30, len(df)):  # البدء من 30 لتوفير تاريخ كافٍ
        current_time = df.index[idx]
        current_df = df.iloc[:idx+1]
        current_price = df.iloc[idx]['close']
        
        # كشف الأحداث
        events = event_detector.detect_events(
            current_df,
            current_price,
            current_time
        )
        
        # إضافة الأحداث للقائمة
        for event in events:
            total_events += 1
            event_type = event.event_type.value
            events_by_type[event_type] = events_by_type.get(event_type, 0) + 1
            
            trigger_queue.add_event(event)
            logger.info(f"📢 Event detected: {event}")
        
        # التحقق من إغلاق الشمعة
        await candle_monitor.check_candle_close(current_time)
        
        # محاكاة تأخير صغير
        await asyncio.sleep(0.01)
    
    # 6. التقرير النهائي
    logger.info("""
╔════════════════════════════════════════════════════════════╗
║   📊 DEMO RESULTS                                          ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    logger.info(f"   🎯 Total Events Detected: {total_events}")
    for event_type, count in events_by_type.items():
        logger.info(f"      - {event_type}: {count}")
    
    logger.info(f"\n   ⚖️ Total Court Sessions: {total_sessions}")
    
    if total_events > 0:
        efficiency = (total_sessions / total_events) * 100
        logger.info(f"   📈 Session Efficiency: {efficiency:.1f}% (sessions/events)")
    
    logger.info(f"\n   💾 All sessions saved to database")
    logger.info(f"   📂 Database: {recorder.db_path}")
    
    logger.info("""
╔════════════════════════════════════════════════════════════╗
║   ✅ DEMO COMPLETED SUCCESSFULLY                           ║
╚════════════════════════════════════════════════════════════╝
    """)

if __name__ == "__main__":
    asyncio.run(demo_event_driven_court())
