"""
⚡ SOVEREIGN PLUGIN: Speed Benchmark
======================================
المصادر: speed_test_judge.py + speed_test_ollama.py + speed_test_ollama_hot.py + speed_test_ollama_optimized.py
الوظيفة: قياس أداء المحرك الأساسي SwingMACD وأداء Ollama.
الواجهة: run_forensic(context: dict) -> dict
الأوضاع: judge_speed | ollama_speed | all (default)
"""
import os
import sys
import time
import logging
import traceback

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("SovereignPlugin.SpeedBenchmark")


# ──────────────────────────────────────────────
# IMPORT GUARDS
# ──────────────────────────────────────────────
try:
    import pandas as pd
    import numpy as np
    PANDAS_OK = True
except ImportError as e:
    PANDAS_OK = False
    PANDAS_ERR = str(e)

try:
    from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
    V4_OK = True
except ImportError as e:
    V4_OK = False
    V4_ERR = str(e)

try:
    import requests
    REQUESTS_OK = True
except ImportError as e:
    REQUESTS_OK = False
    REQUESTS_ERR = str(e)


# ──────────────────────────────────────────────
# BENCHMARK 1: SwingMACD Core Engine Speed
# ──────────────────────────────────────────────
def _bench_judge_speed(context: dict) -> dict:
    """قياس سرعة محرك SwingMACD V4 على 500 شمعة وهمية."""
    if not PANDAS_OK:
        return {"status": "IMPORT_FAILED", "error": PANDAS_ERR}
    if not V4_OK:
        return {"status": "IMPORT_FAILED", "error": V4_ERR}

    try:
        num_candles = int(context.get("num_candles", 500))
        data = {
            "open": np.random.random(num_candles),
            "high": np.random.random(num_candles),
            "low": np.random.random(num_candles),
            "close": np.random.random(num_candles),
            "volume": np.random.random(num_candles),
        }
        df = pd.DataFrame(data)
        sovereign = SwingMACD_Sovereign_V4(debug=False)

        # Warm-up pass
        sovereign.calculate(df.head(100), output_format="dataclass")

        start = time.time()
        sovereign.calculate(df, output_format="dataclass")
        duration_ms = (time.time() - start) * 1000

        if duration_ms < 30:
            grade = "SOVEREIGN_LIGHTNING"
        elif duration_ms < 100:
            grade = "FAST"
        else:
            grade = "LATENCY_DETECTED"

        return {
            "status": "PASS",
            "benchmark": "judge_speed",
            "num_candles": num_candles,
            "duration_ms": round(duration_ms, 2),
            "performance_grade": grade,
        }

    except Exception:
        return {"status": "EXECUTION_FAILED", "benchmark": "judge_speed", "traceback": traceback.format_exc(limit=5)}


# ──────────────────────────────────────────────
# BENCHMARK 2: Ollama Inference Speed
# ──────────────────────────────────────────────
def _bench_ollama_speed(context: dict) -> dict:
    """قياس سرعة استجابة Ollama (يتطلب Ollama شغّال على المنفذ 11434)."""
    if not REQUESTS_OK:
        return {"status": "IMPORT_FAILED", "error": REQUESTS_ERR}

    ollama_url = context.get("ollama_url", "http://127.0.0.1:11434/api/chat")
    model = context.get("model", "qwen2.5:latest")
    timeout = int(context.get("timeout", 30))

    prompt_payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": (
                    "أنت قاضي سيادي. السعر 50000، سعر الافتتاح 49500. "
                    "الاتجاه الإلزامي BUY. "
                    'أجب بصيغة JSON فقط: {"decision": "BUY", "confidence": 95, "reasoning": "Test"}'
                ),
            }
        ],
        "stream": False,
        "format": "json",
    }

    try:
        start = time.time()
        response = requests.post(ollama_url, json=prompt_payload, timeout=timeout)
        duration_ms = (time.time() - start) * 1000

        if response.status_code != 200:
            return {
                "status": "DEGRADED",
                "benchmark": "ollama_speed",
                "http_status": response.status_code,
                "reason": "Non-200 response from Ollama",
            }

        content = response.json().get("message", {}).get("content", "{}")

        if duration_ms < 500:
            grade = "SOVEREIGN_INSTANT"
        elif duration_ms < 2000:
            grade = "STANDARD"
        else:
            grade = "SLOW_CPU_DETECTED"

        return {
            "status": "PASS",
            "benchmark": "ollama_speed",
            "model": model,
            "duration_ms": round(duration_ms, 2),
            "performance_grade": grade,
            "response_sample": content[:200],
        }

    except requests.exceptions.ConnectionError:
        return {
            "status": "DEGRADED",
            "benchmark": "ollama_speed",
            "reason": "Ollama not running — start it with: ollama serve",
        }
    except Exception:
        return {"status": "EXECUTION_FAILED", "benchmark": "ollama_speed", "traceback": traceback.format_exc(limit=5)}


# ──────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────
def run_forensic(context: dict) -> dict:
    """
    واجهة Plugin السيادية — Speed Benchmark.

    Args:
        context: dict يحتوي على:
            mode (str): 'judge_speed' | 'ollama_speed' | 'all' (default)
            num_candles (int): عدد الشمعات لاختبار المحرك (default 500)
            model (str): اسم نموذج Ollama (default 'qwen2.5:latest')
            ollama_url (str): رابط Ollama API
            timeout (int): مهلة الاتصال بالثواني

    Returns:
        dict: تقرير قياس الأداء.
    """
    mode = context.get("mode", "all").lower()

    if mode == "judge_speed":
        return {"judge_benchmark": _bench_judge_speed(context)}

    if mode == "ollama_speed":
        return {"ollama_benchmark": _bench_ollama_speed(context)}

    # default: all
    judge_result = _bench_judge_speed(context)
    ollama_result = _bench_ollama_speed(context)

    judge_ok = judge_result.get("status") == "PASS"
    ollama_ok = ollama_result.get("status") in ("PASS", "DEGRADED")

    return {
        "plugin": "speed_benchmark",
        "overall_status": "AUDITED" if judge_ok else "DEGRADED",
        "judge_benchmark": judge_result,
        "ollama_benchmark": ollama_result,
    }
