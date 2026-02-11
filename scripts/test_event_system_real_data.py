"""
🧪 Event System Test on Real Flashback Data
==============================================

اختبار Event-Driven Court System على بيانات تاريخية حقيقية.
"""

import asyncio
import logging
import sys
import os
import sqlite3
from pathlib import Path

# إضافة مسار المشروع
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
sys.path.insert(0, project_root)

import pandas as pd
from datetime import datetime

# تهيئة Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("ArenaFlows.Test.RealData")

# استيراد المكونات
from src.intelligence.swing_event_detector import SwingEventDetector
from src.court2.trigger_queue import CourtTriggerQueue
from src.core.candle_monitor import SovereignCandleMonitor
from src.court2.event_types import CourtEvent, EventType

def load_flashback_candles(db_path: str, limit: int = 500) -> pd.DataFrame:
    """
    تحميل شموع من flashback database.
    
    Args:
        db_path: مسار قاعدة البيانات
        limit: عدد الشموع المراد تحميلها
        
    Returns:
        DataFrame مع OHLCV data
    """
    logger.info(f"📊 Loading candles from: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        
        # محاولة قراءة من warehouse_candles (البنية الجديدة)
        query = f"""
        SELECT 
            timestamp,
            open,
            high,
            low,
            close,
            volume
        FROM warehouse_candles
        WHERE symbol = 'BTCUSDT' AND timeframe = '15m'
        ORDER BY timestamp ASC
        LIMIT {limit}
        """
        
        try:
            df = pd.read_sql_query(query, conn)
        except:
            # Fallback: محاولة قراءة من candles (البنية القديمة)
            logger.warning("warehouse_candles not found, trying legacy 'candles' table")
            query = f"""
            SELECT 
                timestamp,
                open,
                high,
                low,
                close,
                volume
            FROM candles
            WHERE symbol = 'BTCUSDT'
            ORDER BY timestamp ASC
            LIMIT {limit}
            """
            df = pd.read_sql_query(query, conn)
        
        conn.close()
        
        # تحويل timestamp
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
        
        logger.info(f"   ✅ Loaded {len(df)} candles")
        logger.info(f"   📅 Period: {df.index[0]} to {df.index[-1]}")
        
        return df
        
    except Exception as e:
        logger.error(f"❌ Failed to load candles: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()

async def test_event_system_real_data():
    """اختبار Event System على بيانات حقيقية."""
    
    logger.info("""
╔════════════════════════════════════════════════════════════╗
║   🧪 Event System Test - REAL FLASHBACK DATA              ║
║   Testing Swing Detection on Historical Bitcoin Data      ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    # 1. تحميل بيانات حقيقية
    flashback_db = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_flashback\flashback_v5.db"
    
    df = load_flashback_candles(flashback_db, limit=500)
    
    if df.empty:
        logger.error("❌ No data loaded, cannot proceed")
        return
    
    # 2. تهيئة المكونات
    logger.info("\n🔧 Initializing Event System...")
    
    event_detector = SwingEventDetector(symbol="BTCUSDT")
    trigger_queue = CourtTriggerQueue(cooldown_minutes=15)
    candle_monitor = SovereignCandleMonitor(timeframe_minutes=15)
    
    logger.info("   ✅ Components initialized")
    
    # 3. متغيرات التتبع
    total_events = 0
    events_by_type = {}
    candles_with_events = []
    
    # 4. معالجة الشموع
    logger.info("\n🚀 Processing candles...\n")
    
    for idx in range(50, len(df)):  # البدء من 50 لتوفير تاريخ كافٍ لـ SwingMACD
        current_time = df.index[idx]
        current_df = df.iloc[:idx+1]
        current_price = df.iloc[idx]['close']
        
        # كشف الأحداث
        events = event_detector.detect_events(
            current_df,
            current_price,
            current_time
        )
        
        # تسجيل الأحداث
        if events:
            for event in events:
                total_events += 1
                event_type = event.event_type.value
                events_by_type[event_type] = events_by_type.get(event_type, 0) + 1
                
                trigger_queue.add_event(event)
                candles_with_events.append(idx)
                
                logger.info(f"📢 Event #{total_events}: {event}")
        
        # التحقق من Candle Close (للتجربة)
        await candle_monitor.check_candle_close(current_time)
        
        # محاكاة تأخير صغير
        await asyncio.sleep(0.001)
    
    # 5. التقرير النهائي
    logger.info("""
╔════════════════════════════════════════════════════════════╗
║   📊 TEST RESULTS                                          ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    logger.info(f"   📊 Total Candles Processed: {len(df)}")
    logger.info(f"   🎯 Total Events Detected: {total_events}")
    
    if total_events > 0:
        logger.info(f"\n   📈 Events by Type:")
        for event_type, count in sorted(events_by_type.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / total_events) * 100
            logger.info(f"      • {event_type}: {count} ({percentage:.1f}%)")
        
        logger.info(f"\n   ⚖️ Potential Court Sessions (with 15m cooldown):")
        logger.info(f"      • Total Pending Events: {trigger_queue.get_pending_count()}")
        
        # حساب عدد الجلسات المحتملة
        unique_timeframes = len(set([df.index[i] for i in candles_with_events]))
        logger.info(f"      • Candles with Events: {len(candles_with_events)}")
        logger.info(f"      • Unique 15m Timeframes: {unique_timeframes}")
        
        # كفاءة النظام
        total_possible_sessions = len(df)
        event_efficiency = (total_events / total_possible_sessions) * 100
        logger.info(f"\n   📈 System Efficiency:")
        logger.info(f"      • Event Rate: {event_efficiency:.2f}% (events/candles)")
        logger.info(f"      • Reduction: {100 - event_efficiency:.2f}% fewer sessions")
        
    else:
        logger.warning("   ⚠️ No events detected!")
        logger.warning("   → SwingMACD may need more candles or different parameters")
    
    logger.info("""
╔════════════════════════════════════════════════════════════╗
║   ✅ TEST COMPLETED                                        ║
╚════════════════════════════════════════════════════════════╝
    """)

if __name__ == "__main__":
    asyncio.run(test_event_system_real_data())
