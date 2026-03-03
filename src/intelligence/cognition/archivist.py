"""
🏛️ Cognition Archivist — ReAct Sidecar v2
يستمع لأحكام المحكمة ويحفظ أثر التفكير في ملف مخصص.
يتيح المراجعة العميقة لـ "لماذا" تم اتخاذ قرار التداول.
"""

import json
import logging
import uuid
from datetime import datetime
from typing import Optional


class CognitionArchivist:
    """مُؤرشِف الإدراك — يسجّل كل حكم مع سياقه الكامل.

    Attributes:
        bus: ناقل الأحداث الرئيسي.
        log_path: مسار ملف السجل.
        session_id: معرّف فريد للجلسة الحالية.
        is_running: حالة تشغيل المؤرشف.
        _seen_keys: مجموعة مفاتيح لمنع التكرار.
    """

    def __init__(self, bus, log_path: str = "logs/cognition_trace.log") -> None:
        """تهيئة المؤرشف.

        Args:
            bus: ناقل الأحداث (CoreBus).
            log_path: المسار الكامل لملف السجل.
        """
        self.bus = bus
        self.log_path = log_path
        self.logger = logging.getLogger("CognitionArchivist")
        self.is_running: bool = False
        self.session_id: str = str(uuid.uuid4())[:8]
        self._seen_keys: set = set()

    async def start(self) -> None:
        """تشغيل المؤرشف والاشتراك في الأحداث."""
        self.is_running = True
        self.bus.subscribe("court.verdict", self._on_verdict)
        self.logger.info(
            f"🏛️ Cognition Archivist [{self.session_id}] started → {self.log_path}"
        )

    async def stop(self) -> None:
        """إيقاف المؤرشف."""
        self.is_running = False
        self.logger.info(f"🏛️ Cognition Archivist [{self.session_id}] stopped.")

    def _resolve_timestamp(self, raw_ts) -> Optional[str]:
        """تحويل الـ timestamp من أي صيغة إلى نص ISO.

        - يتعامل مع: Unix epoch (ms أو s)، datetime، str.
        - يرفض تواريخ 1970 (epoch خاطئ).

        Args:
            raw_ts: الطابع الزمني الخام.

        Returns:
            نص ISO أو None إذا كان غير صالح.
        """
        if raw_ts is None:
            return None
        try:
            # حالة: رقم (Unix timestamp)
            if isinstance(raw_ts, (int, float)):
                # تمييز milliseconds عن seconds
                ts_val = raw_ts / 1000.0 if raw_ts > 1e10 else float(raw_ts)
                dt = datetime.fromtimestamp(ts_val)
                # رفض epoch خاطئ (قبل 2000)
                if dt.year < 2000:
                    return None
                return dt.strftime("%Y-%m-%d %H:%M:%S")
            # حالة: datetime مباشر
            if isinstance(raw_ts, datetime):
                if raw_ts.year < 2000:
                    return None
                return raw_ts.strftime("%Y-%m-%d %H:%M:%S")
            # حالة: نص
            ts_str = str(raw_ts)
            if ts_str.startswith("1970"):
                return None
            return ts_str
        except Exception:
            return None

    async def _on_verdict(self, event) -> None:
        """معالجة حكم المحكمة وأرشفته.

        Args:
            event: حدث الحكم الوارد من CoreBus.
        """
        if not self.is_running:
            return

        payload = event.payload
        symbol = payload.get("symbol", "N/A")
        market_ts_raw = payload.get("market_timestamp")

        # --- [FIX-1] إصلاح الـ timestamp ---
        market_ts = self._resolve_timestamp(market_ts_raw)
        system_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        final_ts = market_ts if market_ts else system_ts

        # --- [FIX-2] منع التكرار بمفتاح مركّب ---
        dedup_key = f"{symbol}_{final_ts}_{payload.get('decision', 'WAIT')}"
        if dedup_key in self._seen_keys:
            self.logger.debug(f"[Archivist] Skipped duplicate: {dedup_key}")
            return
        self._seen_keys.add(dedup_key)

        # --- [FIX-3] إضافة session_id ---
        trace = {
            "session_id": self.session_id,
            "timestamp": final_ts,
            "timestamp_market_raw": str(market_ts_raw) if market_ts_raw else None,
            "timestamp_epoch_valid": market_ts is not None,
            "timestamp_flashback": system_ts,
            "close_candle": payload.get("close_price", 0.0),
            "state": payload.get("governor_state", "UNKNOWN"),
            "symbol": symbol,
            "verdict": payload.get("decision", "WAIT"),
            "confidence": payload.get("confidence", 0.0),
            "sovereign_filter": payload.get("sovereign_filter", "N/A"),
            "judges": [],
        }

        # --- [FIX-4] استخراج بيانات القضاة كاملة ---
        votes = payload.get("votes", [])
        for vote in votes:
            justification = vote.get("justification", "")
            comment = vote.get("comment", "")
            reason = justification or comment or "No Reason"
            s_filter = vote.get("sovereign_filter", "APPROVED")

            # تنظيف الطابع السيادي من النص
            if s_filter and s_filter != "APPROVED" and s_filter in reason:
                reason = reason.replace(f" | {s_filter}", "").replace(s_filter, "").strip()

            trace["judges"].append(
                {
                    "id": vote.get("judge_id", "unknown"),
                    "decision": vote.get("decision", "WAIT"),
                    "confidence": vote.get("confidence", 0.0),
                    "reason": reason,
                    "filter": s_filter,
                }
            )

        # --- حفظ في الملف ---
        try:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(trace, ensure_ascii=False) + "\n")
        except Exception as e:
            self.logger.error(f"[Archivist] Failed to archive cognition: {e}")
