"""
📊 SOVEREIGN PLUGIN: Trend Inspector
======================================
المصدر: test_sovereign_trend_engine.py
الوظيفة: فحص محرك الاتجاه السيادي — Regime Detection + MTF Confluence.
الواجهة: run_forensic(context: dict) -> dict
الأوضاع: downtrend_scenario | mtf_confluence | all (default)
"""
import os
import sys
import logging
import traceback

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("SovereignPlugin.TrendInspector")


# ──────────────────────────────────────────────
# IMPORT GUARD
# ──────────────────────────────────────────────
try:
    import pandas as pd
    import numpy as np
    PANDAS_OK = True
except ImportError as e:
    PANDAS_OK = False
    PANDAS_ERR = str(e)

try:
    from src.libraries.indicators.TrendEngine.sovereign_trend_engine import SovereignTrendEngine
    ENGINE_OK = True
except ImportError as e:
    ENGINE_OK = False
    ENGINE_ERR = str(e)

try:
    from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
    V4_OK = True
except ImportError as e:
    V4_OK = False
    V4_ERR = str(e)


# ──────────────────────────────────────────────
# HELPERS
# ──────────────────────────────────────────────
def _load_csv(context: dict) -> "pd.DataFrame | None":
    """تحميل ملف CSV من المسار المحدد في الـ context أو المسار الافتراضي."""
    csv_path = context.get(
        "csv_path",
        os.path.join(
            project_root,
            "data",
            "data_csv_test_jude",
            "BTCUSDT",
            "15m",
            "BTCUSDT_15m_DOWNTREND.csv",
        ),
    )
    if not os.path.exists(csv_path):
        return None, f"CSV not found: {csv_path}"

    df = pd.read_csv(csv_path)
    df.columns = [col.lower() for col in df.columns]
    required = {"close", "high", "low"}
    if not required.issubset(df.columns):
        missing = required - set(df.columns)
        return None, f"Missing columns: {missing}"

    return df, None


def _bias_to_numeric(context_obj: object) -> float:
    """تحويل الـ bias النصي إلى رقم."""
    b = getattr(context_obj, "bias", "NEUTRAL")
    t = getattr(context_obj, "trend", "NEUTRAL")
    mapping = {
        "BULLISH": 1.0,
        "BEARISH": -1.0,
        "CONTINUATION": 1.0 if t == "BULLISH" else -1.0,
        "PULLBACK": -0.5 if t == "BULLISH" else 0.5,
        "WEAKENING": -0.5 if t == "BULLISH" else 0.5,
        "REVERSAL_LIKELY": -1.0 if t == "BULLISH" else 1.0,
        "NEUTRAL": 0.0,
    }
    return mapping.get(b, 0.0)


# ──────────────────────────────────────────────
# SCENARIO: DOWNTREND
# ──────────────────────────────────────────────
def _run_downtrend_scenario(context: dict) -> dict:
    """تشغيل سيناريو DOWNTREND وتحليل آخر 10 شمعات."""
    if not PANDAS_OK:
        return {"status": "IMPORT_FAILED", "error": PANDAS_ERR}
    if not ENGINE_OK:
        return {"status": "IMPORT_FAILED", "error": ENGINE_ERR, "layer": "TrendEngine"}
    if not V4_OK:
        return {"status": "IMPORT_FAILED", "error": V4_ERR, "layer": "SwingMACD_V4"}

    try:
        df, err = _load_csv(context)
        if df is None:
            return {"status": "DEGRADED", "reason": err}

        logger.info("TrendInspector: تشغيل SwingMACD_V4...")
        swing_macd = SwingMACD_Sovereign_V4()
        output = swing_macd.calculate(df.copy(), output_format="dataclass")
        swings = output.get("swings", [])

        df["fvg"] = 0
        df["bos"] = 0
        df["chop_state"] = 0
        df["bias"] = 0.0
        df["fatigue_index"] = 0.0

        for i in range(len(df)):
            current_swings = [s for s in swings if s.index <= i]
            if len(current_swings) >= 2:
                ctx = swing_macd._derive_market_state(current_swings)
                df.at[i, "bias"] = _bias_to_numeric(ctx)
                df.at[i, "fatigue_index"] = float(getattr(ctx, "fatigue_index", 0.0))
                if i % 15 == 0:
                    df.at[i, "fvg"] = -1
                if i % 25 == 0:
                    df.at[i, "bos"] = -1
                if "COIL" in str(getattr(ctx, "sovereign_alert", "")):
                    df.at[i, "chop_state"] = 1

        logger.info("TrendInspector: تشغيل SovereignTrendEngine...")
        engine = SovereignTrendEngine()
        df = engine.detect_regime(df)

        last_10 = []
        for i in range(max(0, len(df) - 10), len(df)):
            row = df.iloc[i]
            try:
                msg = engine.speak(row)
            except Exception:
                msg = "N/A"
            last_10.append({
                "candle_index": i,
                "trend_score": float(row.get("trend_score", 0.0)),
                "bias": float(row.get("bias", 0.0)),
                "fatigue_index": float(row.get("fatigue_index", 0.0)),
                "verdict": msg,
            })

        return {
            "status": "CONSISTENT",
            "scenario": "DOWNTREND",
            "total_candles": len(df),
            "swings_detected": len(swings),
            "last_10_candles": last_10,
        }

    except Exception:
        return {"status": "EXECUTION_FAILED", "traceback": traceback.format_exc(limit=5)}


# ──────────────────────────────────────────────
# SCENARIO: MTF CONFLUENCE
# ──────────────────────────────────────────────
def _run_mtf_confluence(context: dict) -> dict:
    """اختبار التوافق متعدد الإطارات الزمنية (Mock 1H + 4H)."""
    if not PANDAS_OK:
        return {"status": "IMPORT_FAILED", "error": PANDAS_ERR}
    if not ENGINE_OK:
        return {"status": "IMPORT_FAILED", "error": ENGINE_ERR, "layer": "TrendEngine"}
    if not V4_OK:
        return {"status": "IMPORT_FAILED", "error": V4_ERR, "layer": "SwingMACD_V4"}

    try:
        df, err = _load_csv(context)
        if df is None:
            return {"status": "DEGRADED", "reason": err}

        swing_macd = SwingMACD_Sovereign_V4()
        output = swing_macd.calculate(df.copy(), output_format="dataclass")
        swings = output.get("swings", [])

        df["bias"] = 0.0
        df["fatigue_index"] = 0.0
        df["fvg"] = 0
        df["bos"] = 0
        df["chop_state"] = 0

        for i in range(len(df)):
            current_swings = [s for s in swings if s.index <= i]
            if len(current_swings) >= 2:
                ctx = swing_macd._derive_market_state(current_swings)
                df.at[i, "bias"] = _bias_to_numeric(ctx)
                df.at[i, "fatigue_index"] = float(getattr(ctx, "fatigue_index", 0.0))

        engine = SovereignTrendEngine()
        df = engine.detect_regime(df)

        df_1h = pd.DataFrame({"direction": ["DOWN"], "regime": ["TREND"]})
        df_4h = pd.DataFrame({"direction": ["DOWN"], "regime": ["TREND"]})

        confluence_dict = {"15m": df, "1h": df_1h, "4h": df_4h}
        alignment = engine.evaluate_confluence(confluence_dict)

        score = alignment.get("score", 0)
        sovereign_short = score == -100

        return {
            "status": "CONSISTENT",
            "scenario": "MTF_CONFLUENCE",
            "alignment_state": alignment.get("state", "N/A"),
            "alignment_score": score,
            "sovereign_short_approved": sovereign_short,
        }

    except Exception:
        return {"status": "EXECUTION_FAILED", "traceback": traceback.format_exc(limit=5)}


# ──────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────
def run_forensic(context: dict) -> dict:
    """
    واجهة Plugin السيادية — Trend Inspector.

    Args:
        context: dict يحتوي على:
            mode (str): 'downtrend_scenario' | 'mtf_confluence' | 'all' (default)
            csv_path (str): مسار اختياري لملف CSV

    Returns:
        dict: تقرير تحليل محرك الاتجاه.
    """
    mode = context.get("mode", "all").lower()

    if mode == "downtrend_scenario":
        return {"trend_downtrend": _run_downtrend_scenario(context)}

    if mode == "mtf_confluence":
        return {"trend_mtf": _run_mtf_confluence(context)}

    # default: all
    downtrend = _run_downtrend_scenario(context)
    mtf = _run_mtf_confluence(context)

    status_list = [downtrend.get("status"), mtf.get("status")]
    overall = "AUDITED" if all(s == "CONSISTENT" for s in status_list) else "DEGRADED"

    return {
        "plugin": "trend_inspector",
        "overall_status": overall,
        "trend_downtrend": downtrend,
        "trend_mtf": mtf,
    }
