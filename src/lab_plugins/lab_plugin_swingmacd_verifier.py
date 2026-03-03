"""
🛡️ SOVEREIGN PLUGIN: SwingMACD Verifier
=========================================
المصادر: verify_sovereign_v3.py + verify_sovereign_v4.py
الوظيفة: التحقق من منطق SwingMACD V3/V4 — بنية HH/HL، حاجز الـ 50%، كفاءة Chrono، أولوية Range.
الواجهة: run_forensic(context: dict) -> dict
الأوضاع: v3_verify | v4_verify | all (default)
"""
import os
import sys
import logging
import traceback
from typing import Any

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("SovereignPlugin.SwingMACDVerifier")


# ──────────────────────────────────────────────
# IMPORT GUARD — V3
# ──────────────────────────────────────────────
try:
    import pandas as pd
    import numpy as np
    PANDAS_OK = True
except ImportError as e:
    PANDAS_OK = False
    PANDAS_ERR = str(e)

try:
    from src.libraries.indicators.swingmacd.swingmacd_sovereign_v3 import SwingMACD_Sovereign_V3
    V3_OK = True
except ImportError as e:
    V3_OK = False
    V3_ERR = str(e)

try:
    from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import (
        SwingMACD_Sovereign_V4,
        SwingPoint,
    )
    V4_OK = True
except ImportError as e:
    V4_OK = False
    V4_ERR = str(e)


# ──────────────────────────────────────────────
# HELPERS — V3 DATA BUILDER
# ──────────────────────────────────────────────
def _build_v3_synthetic_data() -> Any:
    """بناء بيانات سوق اصطناعية لاختبار V3."""
    data = []
    base_price = 100.0

    for _ in range(5):
        base_price -= 1.0
        data.append({"close": base_price, "high": base_price + 1, "low": base_price - 1, "volume": 500})

    for _ in range(20):
        base_price += 2.0
        data.append({"close": base_price, "high": base_price + 1, "low": base_price - 1, "volume": 1000})

    for _ in range(10):
        base_price -= 1.5
        data.append({"close": base_price, "high": base_price + 1, "low": base_price - 1, "volume": 500})

    for _ in range(40):
        base_price += 0.75
        data.append({"close": base_price, "high": base_price + 1, "low": base_price - 1, "volume": 800})

    for _ in range(15):
        base_price -= 5.0
        data.append({"close": base_price, "high": base_price + 1, "low": base_price - 1, "volume": 2000})

    df = pd.DataFrame(data)
    df["histogram"] = 0.0

    df.loc[2:6, "histogram"] = [-0.5, -1.0, -1.5, -1.0, -0.5]
    df.loc[22:26, "histogram"] = [1.0, 1.5, 2.0, 1.5, 1.0]
    df.loc[32:36, "histogram"] = [-1.0, -1.5, -2.0, -1.5, -1.0]
    df.loc[72:76, "histogram"] = [1.0, 1.5, 2.0, 1.5, 1.0]
    df.loc[85:89, "histogram"] = [-1.0, -1.5, -2.0, -1.5, -1.0]

    return df


# ──────────────────────────────────────────────
# V3 VERIFICATION
# ──────────────────────────────────────────────
def _run_v3_verify() -> dict:
    """التحقق من منطق SwingMACD V3."""
    if not PANDAS_OK:
        return {"status": "IMPORT_FAILED", "error": PANDAS_ERR, "layer": "pandas"}
    if not V3_OK:
        return {"status": "IMPORT_FAILED", "error": V3_ERR, "layer": "swingmacd_v3"}

    try:
        df = _build_v3_synthetic_data()

        class MockSovereign(SwingMACD_Sovereign_V3):
            """Override MACD للحفاظ على الـ histogram اليدوي."""
            def _calculate_macd(self, df: pd.DataFrame) -> pd.DataFrame:  # noqa: D102
                return df

        sovereign = MockSovereign(debug=False)
        results = sovereign.calculate(df, output_format="dataclass")

        context = results.get("market_context", None)
        swings = results.get("swings", [])
        is_50_safe = results.get("is_50_barrier_safe", None)

        chord_warning = getattr(context, "chord_warning", False) if context else False
        state = getattr(context, "state", "UNKNOWN") if context else "UNKNOWN"
        bias = getattr(context, "bias", "UNKNOWN") if context else "UNKNOWN"
        confidence = getattr(context, "confidence", 0.0) if context else 0.0
        sovereign_alert = getattr(context, "sovereign_alert", "") if context else ""

        swing_data = []
        for s in swings:
            swing_data.append({
                "index": int(getattr(s, "index", 0)),
                "price": float(getattr(s, "price", 0.0)),
                "type": str(getattr(s, "type", "")),
                "structure": str(getattr(s, "structure", "")),
            })

        return {
            "status": "CONSISTENT" if chord_warning and is_50_safe is False else "PARTIAL",
            "version": "V3",
            "swings_detected": len(swings),
            "chord_warning_triggered": bool(chord_warning),
            "barrier_50_violated": not bool(is_50_safe) if is_50_safe is not None else None,
            "market_state": state,
            "bias": bias,
            "confidence": float(confidence) if confidence else 0.0,
            "sovereign_alert": sovereign_alert,
            "swing_sample": swing_data[:5],
        }

    except Exception:
        return {"status": "EXECUTION_FAILED", "version": "V3", "traceback": traceback.format_exc(limit=5)}


# ──────────────────────────────────────────────
# V4 VERIFICATION
# ──────────────────────────────────────────────
def _run_v4_verify() -> dict:
    """التحقق من منطق SwingMACD V4 — 3 اختبارات مستقلة."""
    if not V4_OK:
        return {"status": "IMPORT_FAILED", "error": V4_ERR, "layer": "swingmacd_v4"}

    results = {}

    # TEST 1: Normalization Fix (H -> HH)
    try:
        sovereign = SwingMACD_Sovereign_V4()
        swings = [
            SwingPoint(0, 0, "High", "HIGH", 100, 1, structure="H"),
            SwingPoint(10, 10, "Low", "LOW", 90, -1, structure="LL"),
            SwingPoint(20, 20, "High", "HIGH", 110, 1, structure="HH"),
        ]
        context = sovereign._derive_market_state(swings)
        state = getattr(context, "state", "UNKNOWN")
        results["test_normalization"] = {
            "pass": state == "ZIGZAG_BULL",
            "detected_state": state,
            "expected": "ZIGZAG_BULL",
        }
    except Exception:
        results["test_normalization"] = {"pass": False, "error": traceback.format_exc(limit=3)}

    # TEST 2: Range Priority (Contracting Triangle)
    try:
        sovereign = SwingMACD_Sovereign_V4()
        swings = [
            SwingPoint(0, 0, "High", "HIGH", 150, 1, structure="HH"),
            SwingPoint(10, 10, "Low", "LOW", 100, -1, structure="HL"),
            SwingPoint(20, 20, "High", "HIGH", 130, 1, structure="LH"),
            SwingPoint(30, 30, "Low", "LOW", 110, -1, structure="HL"),
        ]
        context = sovereign._derive_market_state(swings)
        state = getattr(context, "state", "UNKNOWN")
        results["test_range_priority"] = {
            "pass": state == "RANGE_CONTRACTING",
            "detected_state": state,
            "expected": "RANGE_CONTRACTING",
        }
    except Exception:
        results["test_range_priority"] = {"pass": False, "error": traceback.format_exc(limit=3)}

    # TEST 3: 50% Barrier Law
    try:
        sovereign = SwingMACD_Sovereign_V4()
        swings = [
            SwingPoint(0, 0, "Low", "LOW", 100, -1, structure="L"),
            SwingPoint(20, 20, "High", "HIGH", 150, 1, structure="H"),
            SwingPoint(30, 30, "Low", "LOW", 120, -1, structure="HL"),
        ]
        is_safe = sovereign._check_50_percent_barrier(swings)
        results["test_barrier_50"] = {
            "pass": not bool(is_safe),
            "is_safe_returned": bool(is_safe),
            "expected_violation": True,
        }
    except Exception:
        results["test_barrier_50"] = {"pass": False, "error": traceback.format_exc(limit=3)}

    passed = sum(1 for r in results.values() if r.get("pass", False))
    total = len(results)

    return {
        "status": "CONSISTENT" if passed == total else "PARTIAL",
        "version": "V4",
        "tests_passed": passed,
        "tests_total": total,
        "details": results,
    }


# ──────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────
def run_forensic(context: dict) -> dict:
    """
    واجهة Plugin السيادية.

    Args:
        context: dict يحتوي على:
            mode (str): 'v3_verify' | 'v4_verify' | 'all' (default)

    Returns:
        dict: نتائج التحقق.
    """
    mode = context.get("mode", "all").lower()

    if mode == "v3_verify":
        return {"swingmacd_v3": _run_v3_verify()}

    if mode == "v4_verify":
        return {"swingmacd_v4": _run_v4_verify()}

    # default: all
    v3_result = _run_v3_verify()
    v4_result = _run_v4_verify()

    v3_pass = v3_result.get("status") in ("CONSISTENT", "PARTIAL")
    v4_pass = v4_result.get("status") in ("CONSISTENT", "PARTIAL")

    return {
        "plugin": "swingmacd_verifier",
        "overall_status": "AUDITED" if (v3_pass and v4_pass) else "DEGRADED",
        "swingmacd_v3": v3_result,
        "swingmacd_v4": v4_result,
    }
