"""
🚪 اختبار بوابة السيادة (Sovereign Gate Test)
-------------------------------------------
يتحقق هذا الملف من قدرة 'بوابة السيادة' (Sovereign Gate) على توجيه الأوامر 
بشكل صحيح بناءً على نمط التشغيل (DEMO أو LIVE)، وحساب الكميات بدقة.
"""
import asyncio
import logging
import sys
import os
from unittest.mock import MagicMock, AsyncMock

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.execution.gate import SovereignGate
from src.core.bus import MessageBus

# إعداد السجلات
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("GateTest")

async def test_gate_demo_buy() -> None:
    """
    اختبار توجيه وحساب أمر شراء في النمط التجريبي (DEMO).
    
    يقوم الاختبار بمحاكاة رصيد وسعر معين، والتأكد من أن البوابة تحسب 
    الكمية الصحيحة (Quantity) بناءً على الرافعة المالية المحددة.
    """
    print("\n🧪 [TEST] SovereignGate - DEMO BUY")
    bus = MessageBus()
    
    # Mock Simulator
    mock_sim = MagicMock()
    mock_sim.current_prices = {"BTCUSDT": 40000.0}
    mock_sim.balances = {"USDT": 10000.0}
    
    # Mock Live Executor
    mock_live = AsyncMock()
    
    gate = SovereignGate(bus, executor_live=mock_live, executor_sim=mock_sim, mode="DEMO", leverage=5.0)
    
    # تفويض المجلس
    mandate = {
        'action': 'BUY',
        'size': 50.0, # 50% من الرصيد
        'symbol': 'BTCUSDT'
    }
    
    # اعتراض رسالة الناقل
    captured_payload = None
    event_received = asyncio.Event()

    async def on_order(event):
        nonlocal captured_payload
        captured_payload = event.payload
        print(f"📥 Captured Bus Message: {captured_payload}")
        event_received.set()

    bus.subscribe("trade.execute_order", on_order)
    
    # تشغيل الناقل
    bus_task = asyncio.create_task(bus.start())
    await asyncio.sleep(0.1) # انتظار التهيئة
    
    # تنفيذ
    await gate.execute_mandate(mandate)
    
    # انتظار الحدث بمهلة زمنية
    try:
        await asyncio.wait_for(event_received.wait(), timeout=2.0)
    except asyncio.TimeoutError:
        print("⚠️ Timeout waiting for bus event.")
    
    # إغلاق الناقل
    await bus.stop()
    bus_task.cancel()
    
    # التحقق
    # رصيد 10000 * 50% = 5000 USDT مخاطرة
    # 5000 * 5 رافعة = 25000 USDT قوة شرائية
    # 25000 / 40000 = 0.625 BTC
    expected_qty = 0.625
    
    if captured_payload and abs(captured_payload['amount'] - expected_qty) < 1e-5:
        print("✅ SUCCESS: Order published with correct quantity.")
    else:
        print(f"❌ FAILURE: Expected {expected_qty}, got {captured_payload.get('amount') if captured_payload else 'None'}")

async def test_gate_live_routing() -> None:
    """
    اختبار التوجيه للنمط الحي (LIVE).
    
    يتحقق من أن البوابة تقوم بتمرير التفويض (Mandate) مباشرة إلى 
    منفذ باينانس الحقيقي عند تفعيل وضع LIVE.
    """
    print("\n🧪 [TEST] SovereignGate - LIVE ROUTING")
    bus = MessageBus()
    
    mock_sim = MagicMock()
    mock_sim.current_prices = {"BTCUSDT": 40000.0}
    mock_sim.balances = {"USDT": 10000.0}
    
    mock_live = AsyncMock()
    
    gate = SovereignGate(bus, executor_live=mock_live, executor_sim=mock_sim, mode="LIVE", leverage=5.0)
    
    mandate = {
        'action': 'SELL',
        'size': 20.0,
        'symbol': 'BTCUSDT'
    }
    
    await gate.execute_mandate(mandate)
    
    # التحقق من استدعاء المنفذ الحي
    if mock_live.execute_mandate.called:
        print("✅ SUCCESS: Live mandate routed to BinanceExecutorV3.")
        args = mock_live.execute_mandate.call_args[0][0]
        print(f"📦 Mandate Sent to Live: {args}")
    else:
        print("❌ FAILURE: Live mandate NOT routed.")

async def main() -> None:
    """
    تشغيل كافة اختبارات البوابة.
    """
    await test_gate_demo_buy()
    await test_gate_live_routing()
    print("\n🎉 Gate Tests Complete.")

if __name__ == "__main__":
    asyncio.run(main())
