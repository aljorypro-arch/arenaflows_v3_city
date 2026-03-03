"""
🚪 SOVEREIGN PLUGIN: Gate Auditor
===================================
المصدر: gate_test.py
الوظيفة: تدقيق بوابة السيادة — التحقق من حساب الكميات والتوجيه بين DEMO/LIVE.
الواجهة: run_forensic(context: dict) -> dict
الأوضاع: demo_buy | live_routing | all (default)
"""
import os
import sys
import logging
import traceback
from unittest.mock import MagicMock, AsyncMock
import asyncio

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("SovereignPlugin.GateAuditor")


# ──────────────────────────────────────────────
# IMPORT GUARD
# ──────────────────────────────────────────────
try:
    from src.execution.gate import SovereignGate
    from src.core.bus import MessageBus
    GATE_OK = True
except ImportError as e:
    GATE_OK = False
    GATE_ERR = str(e)


# ──────────────────────────────────────────────
# TEST 1: DEMO BUY — حساب الكمية
# ──────────────────────────────────────────────
async def _test_demo_buy() -> dict:
    """اختبار توجيه وحساب أمر شراء في النمط التجريبي (DEMO)."""
    if not GATE_OK:
        return {"status": "IMPORT_FAILED", "error": GATE_ERR}

    try:
        bus = MessageBus()

        mock_sim = MagicMock()
        mock_sim.current_prices = {"BTCUSDT": 40000.0}
        mock_sim.balances = {"USDT": 10000.0}

        mock_live = AsyncMock()

        gate = SovereignGate(
            bus,
            executor_live=mock_live,
            executor_sim=mock_sim,
            mode="DEMO",
            leverage=5.0,
        )

        mandate = {"action": "BUY", "size": 50.0, "symbol": "BTCUSDT"}

        captured_payload = None
        event_received = asyncio.Event()

        async def on_order(event: object) -> None:
            nonlocal captured_payload
            captured_payload = event.payload
            event_received.set()

        bus.subscribe("trade.execute_order", on_order)
        bus_task = asyncio.create_task(bus.start())
        await asyncio.sleep(0.1)

        await gate.execute_mandate(mandate)

        try:
            await asyncio.wait_for(event_received.wait(), timeout=2.0)
        except asyncio.TimeoutError:
            pass

        await bus.stop()
        bus_task.cancel()

        # رصيد 10000 * 50% = 5000 USDT → * 5 رافعة = 25000 → / 40000 = 0.625 BTC
        expected_qty = 0.625
        actual_qty = captured_payload.get("amount") if captured_payload else None
        passed = actual_qty is not None and abs(actual_qty - expected_qty) < 1e-5

        return {
            "status": "PASS" if passed else "FAIL",
            "mode": "DEMO",
            "expected_qty": expected_qty,
            "actual_qty": actual_qty,
            "logic": "balance=10000 * size=50% * leverage=5 / price=40000",
        }

    except Exception:
        return {"status": "EXECUTION_FAILED", "traceback": traceback.format_exc(limit=5)}


# ──────────────────────────────────────────────
# TEST 2: LIVE ROUTING
# ──────────────────────────────────────────────
async def _test_live_routing() -> dict:
    """اختبار توجيه الأمر للنمط الحي (LIVE)."""
    if not GATE_OK:
        return {"status": "IMPORT_FAILED", "error": GATE_ERR}

    try:
        bus = MessageBus()

        mock_sim = MagicMock()
        mock_sim.current_prices = {"BTCUSDT": 40000.0}
        mock_sim.balances = {"USDT": 10000.0}

        mock_live = AsyncMock()

        gate = SovereignGate(
            bus,
            executor_live=mock_live,
            executor_sim=mock_sim,
            mode="LIVE",
            leverage=5.0,
        )

        mandate = {"action": "SELL", "size": 20.0, "symbol": "BTCUSDT"}
        await gate.execute_mandate(mandate)

        routed = mock_live.execute_mandate.called
        sent_args = mock_live.execute_mandate.call_args[0][0] if routed else None

        return {
            "status": "PASS" if routed else "FAIL",
            "mode": "LIVE",
            "routed_to_live_executor": routed,
            "mandate_sent": sent_args,
        }

    except Exception:
        return {"status": "EXECUTION_FAILED", "traceback": traceback.format_exc(limit=5)}


# ──────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────
def run_forensic(context: dict) -> dict:
    """
    واجهة Plugin السيادية — Gate Auditor.

    Args:
        context: dict يحتوي على:
            mode (str): 'demo_buy' | 'live_routing' | 'all' (default)

    Returns:
        dict: نتائج تدقيق البوابة.
    """
    mode = context.get("mode", "all").lower()

    if mode == "demo_buy":
        result = asyncio.run(_test_demo_buy())
        return {"gate_demo_buy": result}

    if mode == "live_routing":
        result = asyncio.run(_test_live_routing())
        return {"gate_live_routing": result}

    # default: all
    demo_result = asyncio.run(_test_demo_buy())
    live_result = asyncio.run(_test_live_routing())

    passed = sum(
        1 for r in [demo_result, live_result] if r.get("status") == "PASS"
    )

    return {
        "plugin": "gate_auditor",
        "overall_status": "AUDITED" if passed == 2 else "DEGRADED",
        "tests_passed": passed,
        "tests_total": 2,
        "gate_demo_buy": demo_result,
        "gate_live_routing": live_result,
    }
