"""
🔬 CognitionTrace Analyzer
سكريبت تحليل ملفات cognition_trace.log / cognition_events.log
يُنتج إحصاءات شاملة عن أداء القضاة وأنماط السوق وجودة البيانات.

الاستخدام:
    python scripts/analyze_cognition_trace.py [--log PATH] [--out PATH]
"""

import argparse
import json
import logging
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("CognitionAnalyzer")


# ─────────────────────────────────────────────
# الدوال المساعدة
# ─────────────────────────────────────────────

def load_records(log_path: Path) -> list[dict[str, Any]]:
    """تحميل سجلات JSONL من ملف اللوق.

    Args:
        log_path: مسار ملف اللوق.

    Returns:
        قائمة من القواميس، كل عنصر = سجل واحد.

    Raises:
        SystemExit: إذا لم يوجد الملف.
    """
    if not log_path.exists():
        logger.error(f"الملف غير موجود: {log_path}")
        sys.exit(1)

    records: list[dict[str, Any]] = []
    corrupt: int = 0

    with open(log_path, encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                corrupt += 1
                logger.warning(f"سطر تالف #{line_num}: {line[:60]}...")

    logger.info(f"✅ تم تحميل {len(records)} سجل | تالف: {corrupt}")
    return records


def detect_duplicates(records: list[dict]) -> int:
    """احتساب عدد السجلات المكررة بناءً على (symbol + timestamp + verdict).

    Args:
        records: قائمة السجلات.

    Returns:
        عدد التكرارات.
    """
    seen: set = set()
    dupes: int = 0
    for r in records:
        key = f"{r.get('symbol')}_{r.get('timestamp')}_{r.get('verdict')}"
        if key in seen:
            dupes += 1
        seen.add(key)
    return dupes


def detect_bad_timestamps(records: list[dict]) -> int:
    """عد السجلات ذات timestamp عام 1970 (epoch خاطئ).

    Args:
        records: قائمة السجلات.

    Returns:
        عدد السجلات ذات الـ timestamp الخاطئ.
    """
    return sum(
        1 for r in records
        if str(r.get("timestamp", "")).startswith("1970")
    )


# ─────────────────────────────────────────────
# دوال التحليل
# ─────────────────────────────────────────────

def analyze_verdicts(records: list[dict]) -> dict[str, int]:
    """توزيع الأحكام (WAIT / BUY / SELL).

    Args:
        records: قائمة السجلات.

    Returns:
        قاموس verdict → عدد.
    """
    return dict(Counter(r.get("verdict", "UNKNOWN") for r in records))


def analyze_states(records: list[dict]) -> dict[str, int]:
    """توزيع حالات السوق (TREND / RANGE / TRANSITION / ...).

    Args:
        records: قائمة السجلات.

    Returns:
        قاموس state → عدد.
    """
    return dict(Counter(r.get("state") or "UNKNOWN" for r in records))


def analyze_judges(records: list[dict]) -> dict[str, dict]:
    """إحصاءات لكل قاضٍ: عدد الأصوات وتوزيع القرارات ومتوسط الثقة.

    Args:
        records: قائمة السجلات.

    Returns:
        قاموس judge_id → {votes, decisions, avg_confidence, no_reason_count}.
    """
    judge_stats: dict[str, Any] = defaultdict(
        lambda: {"votes": 0, "decisions": Counter(), "confidence_sum": 0.0, "no_reason": 0}
    )

    for r in records:
        for j in r.get("judges", []):
            jid = j.get("id", "unknown")
            judge_stats[jid]["votes"] += 1
            judge_stats[jid]["decisions"][j.get("decision", "WAIT")] += 1
            judge_stats[jid]["confidence_sum"] += float(j.get("confidence", 0.0))
            if j.get("reason", "") in ("No Reason", "", None):
                judge_stats[jid]["no_reason"] += 1

    result: dict[str, dict] = {}
    for jid, stats in judge_stats.items():
        votes = stats["votes"]
        result[jid] = {
            "total_votes": votes,
            "decisions": dict(stats["decisions"]),
            "avg_confidence": round(stats["confidence_sum"] / votes, 4) if votes else 0.0,
            "no_reason_pct": round(stats["no_reason"] / votes * 100, 1) if votes else 0.0,
        }
    return result


def analyze_wait_reasons(records: list[dict]) -> dict[str, int]:
    """أكثر أسباب WAIT تكراراً عبر كل القضاة.

    Args:
        records: قائمة السجلات.

    Returns:
        قاموس reason → عدد (مرتّب تنازلياً).
    """
    reasons: Counter = Counter()
    for r in records:
        if r.get("verdict") == "WAIT":
            for j in r.get("judges", []):
                reason = j.get("reason", "No Reason") or "No Reason"
                if reason != "No Reason":
                    reasons[reason] += 1
    return dict(reasons.most_common(15))


def analyze_sessions(records: list[dict]) -> dict[str, int]:
    """عدد السجلات لكل session_id.

    Args:
        records: قائمة السجلات.

    Returns:
        قاموس session_id → عدد السجلات.
    """
    return dict(Counter(r.get("session_id", "legacy") for r in records))


def analyze_state_verdict_matrix(records: list[dict]) -> dict[str, dict[str, int]]:
    """مصفوفة state × verdict — كم حكم BUY/SELL/WAIT في كل حالة سوق.

    Args:
        records: قائمة السجلات.

    Returns:
        قاموس state → {verdict → عدد}.
    """
    matrix: dict[str, Counter] = defaultdict(Counter)
    for r in records:
        state = r.get("state", "UNKNOWN") or "UNKNOWN"
        verdict = r.get("verdict", "WAIT")
        matrix[state][verdict] += 1
    return {state: dict(counts) for state, counts in matrix.items()}


# ─────────────────────────────────────────────
# التقرير النهائي
# ─────────────────────────────────────────────

def print_report(log_path: Path, records: list[dict]) -> None:
    """طباعة تقرير التحليل الكامل في الطرفية.

    Args:
        log_path: مسار الملف المحلَّل.
        records: قائمة السجلات.
    """
    total = len(records)
    dupes = detect_duplicates(records)
    bad_ts = detect_bad_timestamps(records)
    verdicts = analyze_verdicts(records)
    states = analyze_states(records)
    judges = analyze_judges(records)
    wait_reasons = analyze_wait_reasons(records)
    sessions = analyze_sessions(records)
    sv_matrix = analyze_state_verdict_matrix(records)

    sep = "─" * 60

    print(f"\n{'═'*60}")
    print(f"  🔬 COGNITION TRACE ANALYZER")
    print(f"  📄 {log_path.name}  |  {total} سجل")
    print(f"{'═'*60}")

    # ─── جودة البيانات ───
    print(f"\n{sep}")
    print("📊 جودة البيانات")
    print(sep)
    print(f"  ⚠️  سجلات مكررة     : {dupes} ({round(dupes/total*100,1)}%)")
    print(f"  🚨 timestamp 1970   : {bad_ts} ({round(bad_ts/total*100,1)}%)")
    print(f"  ✅ سجلات نظيفة      : {total - dupes - bad_ts}")

    # ─── الأحكام ───
    print(f"\n{sep}")
    print("⚖️  توزيع الأحكام")
    print(sep)
    for verdict, count in sorted(verdicts.items(), key=lambda x: -x[1]):
        pct = round(count / total * 100, 1)
        bar = "█" * int(pct / 2)
        print(f"  {verdict:<10} {count:>5}  {pct:>5}%  {bar}")

    # ─── حالات السوق ───
    print(f"\n{sep}")
    print("🌊 توزيع حالات السوق")
    print(sep)
    for state, count in sorted(states.items(), key=lambda x: -x[1]):
        pct = round(count / total * 100, 1)
        print(f"  {state:<20} {count:>5}  {pct:>5}%")

    # ─── مصفوفة State × Verdict ───
    print(f"\n{sep}")
    print("🔀 مصفوفة State × Verdict (فرص خضراء أو شبه خضراء)")
    print(sep)
    print(f"  {'STATE':<20} {'WAIT':>6} {'BUY':>6} {'SELL':>6}")
    for state, counts in sorted(sv_matrix.items()):
        w = counts.get("WAIT", 0)
        b = counts.get("BUY", 0)
        s = counts.get("SELL", 0)
        flag = " ← 🟢 دخول" if (b + s) > 0 else ""
        print(f"  {state:<20} {w:>6} {b:>6} {s:>6}{flag}")

    # ─── القضاة ───
    print(f"\n{sep}")
    print("👨‍⚖️ إحصاءات القضاة")
    print(sep)
    for jid, stats in judges.items():
        print(f"\n  [{jid}]")
        print(f"    أصوات     : {stats['total_votes']}")
        print(f"    قرارات    : {stats['decisions']}")
        print(f"    ثقة متوسط  : {stats['avg_confidence']}")
        print(f"    بدون سبب  : {stats['no_reason_pct']}%")

    # ─── أسباب WAIT ───
    print(f"\n{sep}")
    print("🔴 أبرز أسباب WAIT (غير No Reason)")
    print(sep)
    if wait_reasons:
        for reason, count in wait_reasons.items():
            print(f"  {count:>4}× | {reason[:55]}")
    else:
        print("  ⚠️  كل حالات WAIT سببها 'No Reason' — الـ judges لا تُمرّر justification")

    # ─── الجلسات ───
    print(f"\n{sep}")
    print("🟦 الجلسات (session_id)")
    print(sep)
    for sid, count in sessions.items():
        print(f"  [{sid}]  {count} سجل")

    print(f"\n{'═'*60}\n")


def export_json(records: list[dict], out_path: Path) -> None:
    """تصدير ملخص التحليل إلى JSON.

    Args:
        records: قائمة السجلات.
        out_path: مسار ملف الإخراج.
    """
    summary = {
        "total_records": len(records),
        "duplicates": detect_duplicates(records),
        "bad_timestamps": detect_bad_timestamps(records),
        "verdicts": analyze_verdicts(records),
        "states": analyze_states(records),
        "judges": analyze_judges(records),
        "wait_reasons": analyze_wait_reasons(records),
        "sessions": analyze_sessions(records),
        "state_verdict_matrix": analyze_state_verdict_matrix(records),
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    logger.info(f"📁 تقرير JSON محفوظ: {out_path}")


# ─────────────────────────────────────────────
# نقطة الدخول
# ─────────────────────────────────────────────

def main() -> None:
    """نقطة الدخول الرئيسية للسكريبت."""
    parser = argparse.ArgumentParser(
        description="تحليل ملفات cognition_trace.log"
    )
    parser.add_argument(
        "--log",
        type=str,
        default="logs/cognition_trace.log",
        help="مسار ملف اللوق (JSONL)",
    )
    parser.add_argument(
        "--out",
        type=str,
        default=None,
        help="مسار تصدير JSON (اختياري)",
    )
    args = parser.parse_args()

    log_path = Path(args.log)
    records = load_records(log_path)

    if not records:
        logger.error("لا توجد سجلات صالحة للتحليل.")
        sys.exit(1)

    print_report(log_path, records)

    if args.out:
        export_json(records, Path(args.out))


if __name__ == "__main__":
    main()
