"""
سكربت اختبار نظام البيانات السيادي
يقوم بتحميل البيانات واختبار التجميع والتكامل مع SovereignReplay
"""
import asyncio
import logging
import sys
import os

# إضافة المسار الجذري للمشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.data.data_vault import DataVault
from src.agents.replay_agent_v2 import SovereignReplay
from src.core.bus import MessageBus, ArenaEvent

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s'
)
logger = logging.getLogger("DataSystemTest")


async def test_data_vault():
    """اختبار خزينة البيانات"""
    logger.info("=" * 60)
    logger.info("🧪 اختبار خزينة البيانات السيادية")
    logger.info("=" * 60)
    
    vault = DataVault()
    
    # عرض الرموز المتاحة
    symbols = vault.get_available_symbols()
    logger.info(f"\n📊 الرموز المتاحة: {symbols}\n")
    
    if not symbols:
        logger.warning("⚠️ لا توجد بيانات متاحة!")
        logger.info("قم بتشغيل: python scripts/download_historical_data.py")
        return None
    
    # عرض معلومات كل رمز
    for symbol in symbols:
        info = vault.get_data_info(symbol)
        logger.info(f"🔍 معلومات {symbol}:")
        for key, value in info.items():
            logger.info(f"   {key}: {value}")
        logger.info("")
    
    # اختبار التجميع
    symbol = symbols[0]
    logger.info(f"\n🧪 اختبار التجميع لـ {symbol}:")
    
    for tf in ["1m", "5m", "15m", "1h", "4h", "1d"]:
        df = vault.get_data(symbol, timeframe=tf)
        logger.info(f"   {tf}: {len(df)} شمعة")
    
    return vault


async def test_replay_integration(vault: DataVault):
    """اختبار التكامل مع SovereignReplay"""
    logger.info("\n" + "=" * 60)
    logger.info("🧪 اختبار التكامل مع SovereignReplay")
    logger.info("=" * 60)
    
    bus = MessageBus()
    
    try:
        await bus.start()
        
        # إنشاء وكيل إعادة البث
        logger.info("📡 إنشاء وكيل إعادة البث...")
        replay = SovereignReplay(
            name="TestReplay",
            bus=bus,
            symbol="BTCUSDT",
            timeframe="5m",
            data_vault=vault
        )
        
        logger.info("⚙️ تهيئة الوكيل...")
        await replay.setup()
        
        # بث 100 شمعة كاختبار
        logger.info("\n⏳ بدء بث 100 شمعة كاختبار...")
        await replay.start_warp(speed=50, max_candles=100)
        
        logger.info("\n✅ اكتمل اختبار التكامل!")
        
    except Exception as e:
        logger.error(f"\n❌ فشل اختبار التكامل: {e}")
        import traceback
        logger.error(traceback.format_exc())
    finally:
        await bus.stop()


async def main():
    """الدالة الرئيسية"""
    # اختبار خزينة البيانات
    vault = await test_data_vault()
    
    if vault and vault.get_available_symbols():
        # اختبار التكامل
        await test_replay_integration(vault)
    
    logger.info("\n" + "=" * 60)
    logger.info("🎉 اكتملت جميع الاختبارات!")
    logger.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
