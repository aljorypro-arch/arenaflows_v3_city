"""
🗂️ SOVEREIGN PLUGIN: Data Probe
==================================
المصادر: test_data_system.py + inspect_parquet.py + diagnose_v4_states.py + ai_interaction_demo.py + bootstrap_test.py
الوظيفة: فحص صحة البيانات (Parquet/CSV/DataVault)، تشخيص حالات السوق V4، عرض Bus النمطي.
الواجهة: run_forensic(context: dict) -> dict
الأوضاع: parquet_inspect | v4_state_diagnosis | data_vault_check | bus_demo | all (default)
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
logger = logging.getLogger("SovereignPlugin.DataProbe")

# ──────────────────────────────────────────────
# IMPORT GUARDS
# ──────────────────────────────────────────────
try:
    import pandas as pd
    PANDAS_OK = True
except ImportError as e:
    PANDAS_OK = False
    PANDAS_ERR = str(e)

try:
    from src.data.data_vault import DataVault
    VAULT_OK = True
except ImportError as e:
    VAULT_OK = False
    VAULT_ERR = str(e)

try:
    from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
    V4_OK = True
except ImportError as e:
    V4_OK = False
    V4_ERR = str(e)

try:
    from src.core.bus import MessageBus, ArenaEvent
    BUS_OK = True
except ImportError as e:
    BUS_OK = False
    BUS_ERR = str(e)


# ──────────────────────────────────────────────
# MODE 1: PARQUET INSPECT
# ──────────────────────────────────────────────
def _parquet_inspect(context: dict) -> dict:
    """فحص ملف Parquet وعرض مخططه وأول صف."""
    if not PANDAS_OK:
        return {"status": "IMPORT_FAILED", "error": PANDAS_ERR}

    parquet_path = context.get(
        "parquet_path",
        os.path.join(project_root, "data", "parquet_db", "BTCUSDT_15m.parquet"),
    )

    if not os.path.exists(parquet_path):
        return {
            "status": "DEGRADED",
            "reason": f"Parquet file not found: {parquet_path}",
            "tip": "Run: python scripts/download_historical_data.py",
        }

    try:
        df = pd.read_parquet(parquet_path)
        first_row = df.iloc[0].to_dict() if len(df) > 0 else {}
        first_row_clean = {k: str(v) for k, v in first_row.items()}

        return {
            "status": "CONSISTENT",
            "mode": "parquet_inspect",
            "parquet_path": parquet_path,
            "total_rows": len(df),
            "columns": df.columns.tolist(),
            "dtypes": {c: str(df[c].dtype) for c in df.columns},
            "first_row_sample": first_row_clean,
        }
    except Exception:
        return {"status": "EXECUTION_FAILED", "mode": "parquet_inspect", "traceback": traceback.format_exc(limit=5)}


# ──────────────────────────────────────────────
# MODE 2: V4 STATE DIAGNOSIS
# ──────────────────────────────────────────────
def _v4_state_diagnosis(context: dict) -> dict:
    """تشخيص توزيع حالات السوق V4 على ملف CSV."""
    if not PANDAS_OK:
        return {"status": "IMPORT_FAILED", "error": PANDAS_ERR}
    if not V4_OK:
        return {"status": "IMPORT_FAILED", "error": V4_ERR}

    csv_path = context.get(
        "csv_path",
        os.path.join(project_root, "data", "flashback_data_15m.csv"),
    )

    if not os.path.exists(csv_path):
        return {
            "status": "DEGRADED",
            "reason": f"CSV not found: {csv_path}",
        }

    try:
        from collections import Counter

        df = pd.read_csv(csv_path)
        engine = SwingMACD_Sovereign_V4(debug=False)
        results = engine.calculate(df, include_waves=True, output_format="dataclass")
        candles = results.get("candles", [])

        states = [c.get("market_state_name", "UNDEFINED") for c in candles]
        state_counts = Counter(states)

        distribution = []
        for state, count in state_counts.most_common():
            pct = round((count / len(candles)) * 100, 2) if candles else 0.0
            distribution.append({"state": state, "count": count, "percentage": pct})

        range_states = [s for s in states if "RANGE" in s or "FLAT" in s]
        specific_ranges = [s for s in range_states if s not in ("RANGING_BULL", "RANGING_BEAR")]
        range_detected = len(specific_ranges) > 0

        last_20 = []
        for i in range(max(0, len(candles) - 20), len(candles)):
            c = candles[i]
            last_20.append({
                "index": i,
                "chain": str(c.get("swing_structure_chain", "")),
                "state": str(c.get("market_state_name", "")),
            })

        return {
            "status": "CONSISTENT",
            "mode": "v4_state_diagnosis",
            "total_candles": len(candles),
            "state_distribution": distribution,
            "specific_range_detected": range_detected,
            "specific_range_count": len(specific_ranges),
            "last_20_candles": last_20,
        }

    except Exception:
        return {"status": "EXECUTION_FAILED", "mode": "v4_state_diagnosis", "traceback": traceback.format_exc(limit=5)}


# ──────────────────────────────────────────────
# MODE 3: DATA VAULT CHECK
# ──────────────────────────────────────────────
def _data_vault_check(context: dict) -> dict:
    """فحص DataVault — الرموز المتاحة والتجميع."""
    if not VAULT_OK:
        return {"status": "IMPORT_FAILED", "error": VAULT_ERR}
    if not PANDAS_OK:
        return {"status": "IMPORT_FAILED", "error": PANDAS_ERR}

    try:
        vault = DataVault()
        symbols = vault.get_available_symbols()

        if not symbols:
            return {
                "status": "DEGRADED",
                "mode": "data_vault_check",
                "reason": "No symbols available in DataVault",
                "tip": "Run: python scripts/download_historical_data.py",
            }

        timeframes = ["1m", "5m", "15m", "1h", "4h", "1d"]
        symbol = symbols[0]
        tf_summary = {}
        for tf in timeframes:
            try:
                df_tf = vault.get_data(symbol, timeframe=tf)
                tf_summary[tf] = len(df_tf)
            except Exception as e:
                tf_summary[tf] = f"ERROR: {e}"

        symbols_info = []
        for sym in symbols[:5]:
            try:
                info = vault.get_data_info(sym)
                symbols_info.append({"symbol": sym, "info": {k: str(v) for k, v in info.items()}})
            except Exception:
                symbols_info.append({"symbol": sym, "info": "N/A"})

        return {
            "status": "CONSISTENT",
            "mode": "data_vault_check",
            "available_symbols": symbols,
            "sample_symbol": symbol,
            "aggregation_counts": tf_summary,
            "symbols_info_sample": symbols_info,
        }

    except Exception:
        return {"status": "EXECUTION_FAILED", "mode": "data_vault_check", "traceback": traceback.format_exc(limit=5)}


# ──────────────────────────────────────────────
# MODE 4: BUS DEMO (دمج bootstrap_test + ai_interaction_demo)
# ──────────────────────────────────────────────
def _bus_demo(context: dict) -> dict:
    """محاكاة دورة حياة Bus — publish/subscribe بدون وكلاء حيين."""
    if not BUS_OK:
        return {"status": "IMPORT_FAILED", "error": BUS_ERR}

    import asyncio

    async def _simulate() -> dict:
        try:
            bus = MessageBus()
            events_captured = []

            async def on_market(event: ArenaEvent) -> None:
                price = event.payload.get("price", 0)
                events_captured.append({
                    "channel": "market.data",
                    "price": price,
                    "sender": event.sender,
                    "high_momentum": price > 100,
                })

            bus.subscribe("market.data", on_market)
            bus_task = asyncio.create_task(bus.start())
            await asyncio.sleep(0.1)

            await bus.publish("market.data", {"price": 105.5}, sender="Sovereign_Simulator")
            await bus.publish("market.data", {"price": 88.0}, sender="Sovereign_Simulator")
            await asyncio.sleep(0.5)

            await bus.stop()
            bus_task.cancel()

            return {
                "status": "CONSISTENT",
                "mode": "bus_demo",
                "events_captured": len(events_captured),
                "events": events_captured,
            }

        except Exception:
            return {"status": "EXECUTION_FAILED", "mode": "bus_demo", "traceback": traceback.format_exc(limit=5)}

    try:
        return asyncio.run(_simulate())
    except RuntimeError:
        # event loop already running (Jupyter etc.)
        loop = asyncio.new_event_loop()
        result = loop.run_until_complete(_simulate())
        loop.close()
        return result


# ──────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────
def run_forensic(context: dict) -> dict:
    """
    واجهة Plugin السيادية — Data Probe.

    Args:
        context: dict يحتوي على:
            mode (str): 'parquet_inspect' | 'v4_state_diagnosis' | 'data_vault_check' | 'bus_demo' | 'all' (default)
            parquet_path (str): مسار اختياري لملف Parquet
            csv_path (str): مسار اختياري لملف CSV

    Returns:
        dict: تقرير فحص البيانات.
    """
    mode = context.get("mode", "all").lower()

    dispatch = {
        "parquet_inspect": lambda: {"parquet": _parquet_inspect(context)},
        "v4_state_diagnosis": lambda: {"v4_diagnosis": _v4_state_diagnosis(context)},
        "data_vault_check": lambda: {"data_vault": _data_vault_check(context)},
        "bus_demo": lambda: {"bus": _bus_demo(context)},
    }

    if mode in dispatch:
        return dispatch[mode]()

    # default: all
    parquet = _parquet_inspect(context)
    v4_diag = _v4_state_diagnosis(context)
    vault = _data_vault_check(context)
    bus = _bus_demo(context)

    statuses = [parquet.get("status"), v4_diag.get("status"), vault.get("status"), bus.get("status")]
    ok_count = sum(1 for s in statuses if s in ("CONSISTENT", "DEGRADED"))

    return {
        "plugin": "data_probe",
        "overall_status": "AUDITED" if ok_count == 4 else "PARTIAL",
        "parquet": parquet,
        "v4_diagnosis": v4_diag,
        "data_vault": vault,
        "bus": bus,
    }
