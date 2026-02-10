import asyncio
import logging

from src.core.bus import MessageBus, ArenaEvent
from src.agents.oracle_agent import OracleAgent

# إعداد اللوجر لرؤية ما يحدث بوضوح
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("TestRunner")

async def run_oracle_comprehensive_test():
    bus = MessageBus()
    # ⚡ تشغيل الباص في الخلفية (مهم جداً!)
    bus_task = asyncio.create_task(bus.start())
    
    oracle = OracleAgent("OracleSage", bus)
    await oracle.setup()

    print("\n" + "="*50)
    print("🧠 بدء اختبار شامل لقدرات العراف (Oracle Comprehensive Test)")
    print("="*50 + "\n")

    # --- WARMUP PHASE ---
    print("🔥 جاري التسخين (Feeding Warmup Data)...")
    for i in range(10):
        await bus.publish("market.ohlcv", {"timestamp": i*60, "open": 100, "high": 100, "low": 100, "close": 100}, sender="WARMUP")
    await asyncio.sleep(0.1)

    # --- سيناريو 1: ضربة الملك (CRT) ---
    print("🧪 1. اختبار نمط 'ضربة الملك' (CRT)...")
    # شمعة 1 (الأم الهابطة)
    await bus.publish("market.ohlcv", {"timestamp": 1000, "open": 100, "high": 105, "low": 90, "close": 92}, sender="TEST")
    # شمعة 2 (الداخلية)
    await bus.publish("market.ohlcv", {"timestamp": 1060, "open": 93, "high": 98, "low": 94, "close": 96}, sender="TEST")
    # شمعة 3 (اختراق للأعلى - الضربة)
    await bus.publish("market.ohlcv", {"timestamp": 1120, "open": 96, "high": 110, "low": 95, "close": 108}, sender="TEST")
    await asyncio.sleep(0.5)

    # --- سيناريو 2: تمركز صناع السوق (Bullish Order Block) ---
    print("\n🧪 2. اختبار تمركز صناع السوق (Bullish OB)...")
    # نحتاج 5 شموع على الأقل لتفعيل المنطق
    # شمعة حمراء (البلوك المحتمل)
    await bus.publish("market.ohlcv", {"timestamp": 1180, "open": 108, "high": 109, "low": 100, "close": 102}, sender="TEST")
    # شمعة خضراء قوية جداً (انطلاق) تكسر قمة سابقة
    await bus.publish("market.ohlcv", {"timestamp": 1240, "open": 102, "high": 120, "low": 102, "close": 118}, sender="TEST")
    await asyncio.sleep(0.5)
    
    # تحقق يدوي هل تم الحفظ؟
    if oracle.order_blocks:
        print(f"✅ تم رصد {len(oracle.order_blocks)} بلوك! (Order Block Detected)")
        print(f"   التفاصيل: {oracle.order_blocks[-1]}")
    else:
        print("❌ لم يتم رصد البلوك.")

    # --- سيناريو 3: سحب السيولة (Liquidity Sweep) ---
    print("\n🧪 3. اختبار سحب السيولة (Judas Swing)...")
    # تحديد قاع (Swing Low) - نحتاج نمط قاع (عالي - منخفض - عالي)
    # شمعة 1
    await bus.publish("market.ohlcv", {"timestamp": 1300, "open": 118, "high": 119, "low": 110, "close": 115}, sender="TEST")
    # شمعة 2 (القاع - Pivot)
    await bus.publish("market.ohlcv", {"timestamp": 1360, "open": 115, "high": 116, "low": 105, "close": 112}, sender="TEST") # Low 105
    # شمعة 3 (تأكيد القاع)
    await bus.publish("market.ohlcv", {"timestamp": 1420, "open": 112, "high": 115, "low": 108, "close": 114}, sender="TEST")
    
    await asyncio.sleep(0.1) # دع الأوراكل يعالج القاع
    
    # الآن.. شمعة تسحب السيولة وتغلق فوق القاع (105)
    # Open 114, Low 100 (كسر 105), Close 106 (عاد فوقه)
    await bus.publish("market.ohlcv", {"timestamp": 1480, "open": 114, "high": 115, "low": 100, "close": 106}, sender="TEST")
    await asyncio.sleep(0.5)

    # --- سيناريو 4: تحول الهيكلية (MSS) ---
    print("\n🧪 4. اختبار تحول الهيكلية (MSS)...")
    # لدينا قمة عند 120 (من شمعة البلوك)
    # شمعة تكسر القمة 120 وتغلق فوقها
    await bus.publish("market.ohlcv", {"timestamp": 1540, "open": 106, "high": 125, "low": 105, "close": 122}, sender="TEST")
    await asyncio.sleep(0.5)
    
    if oracle.trend == "BULLISH":
        print(f"✅ الأوراكل يعلن: الاتجاه {oracle.trend} (MSS Confirmed)")
    else:
        print(f"❌ الأوراكل لا يزال: {oracle.trend}")

    print("\n" + "="*50)
    print("🏁 انتهى الاختبار.")
    print("="*50)
    
    await bus.stop()
    await bus_task


if __name__ == "__main__":
    asyncio.run(run_oracle_comprehensive_test())
