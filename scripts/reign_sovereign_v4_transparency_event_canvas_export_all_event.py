"""
⚡📊 الوميض المرتد السيادي - نظام شفافية الأحداث الكاملة
Event Transparency Layer - Sovereign Flashback Engine
الهدف: تسجيل كل الأحداث المكتشفة لكل شمعة + أسباب كل صفقة
المخرج: JSONL files قابلة للتحليل الإحصائي اللاحق

⚠️ هذا الملف لا يُعدّل الملف الأصلي أبداً
"""

import os
import sys
import asyncio
import time
import logging
import json
import websockets
from datetime import datetime, timedelta
from typing import Optional
import pandas as pd
from tqdm import tqdm

# Setup Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

import src.court2.config as court_config
import src.court2.mizan as mizan
# 🔥 Hard-Patch Council Config for Backtest
court_config.REQUIRED_JUDGES = {"Strategy_Judge_Sovereign_V5_Pure"}
court_config.DEGRADED_POSITION_REDUCTION = 1.0
court_config.CONSENSUS_THRESHOLD = 0.01
court_config.ROUND1_TIMEOUT_SEC = 20.0  # 🔥 Optimized for AI judges
mizan.CONSENSUS_THRESHOLD = 0.01
mizan.ELITE_PERCENTILE = 1.0

from src.core.anti_spaghetti_guard import activate_guard
activate_guard()

from src.core.bus import MessageBus
from src.court2.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court2.data_warehouse import warehouse
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
from src.intelligence.cognition.archivist import CognitionArchivist
from src.libraries.indicators.uranus.uranus_v2 import UranusLibrary, MarketStructureEvent
from src.governor.sovereign_governor import SovereignGovernor

# ==============================================================================
# 📋 LOGGING SETUP
# ==============================================================================
# 🔥 التعديل السيادي: توجيه كافة السجلات للمجلد المخصص
target_base_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "court_flashback", "3")
os.makedirs(target_base_dir, exist_ok=True)

log_file = os.path.join(target_base_dir, "reign_flashback_all_events.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler(log_file, mode='w', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("SovereignEventTransparency")
logger.info(f"📝 Event Transparency Logger started (Custom Path) → {log_file}")

# ==============================================================================
# 🎮 SIMULATION CONFIG
# ==============================================================================
SIMULATION_DELAY_SEC = 0.05  # 🔥 تم الضبط ليكون سريعاً وسلساً للمراقبة

# ==============================================================================
# 🏛️ EventCaptureLayer — طبقة التقاط الأحداث السيادية
# ==============================================================================
class EventCaptureLayer:
    """
    طبقة الشفافية الكاملة — تلتقط كل الأحداث المكتشفة لكل شمعة.

    المخرجات:
    - candle_events.jsonl: سجل كل شمعة بتفصيلها الكامل
    - trade_causation.jsonl: كل صفقة + الأحداث التي سببتها + النتيجة
    - summary.log: ملخص نصي للقراءة البشرية
    """

    def __init__(self, output_dir: str, deferred_db_sync: bool = False) -> None:
        """
        تهيئة طبقة التقاط الأحداث.

        Args:
            output_dir: مسار مجلد المخرجات (logs/)
            deferred_db_sync: هل نؤجل تسجيل قاعدة البيانات حتى نهاية المحاكاة؟
        """
        self.output_dir = output_dir
        self.deferred_db_sync = deferred_db_sync
        os.makedirs(output_dir, exist_ok=True)

        # مسارات الملفات
        self.candle_events_path = os.path.join(output_dir, "flashback_candle_events.jsonl")
        self.trade_causation_path = os.path.join(output_dir, "flashback_trade_causation.jsonl")
        self.summary_path = os.path.join(output_dir, "flashback_all_events_summary.log")

        # تنظيف الملفات القديمة
        for p in [self.candle_events_path, self.trade_causation_path, self.summary_path]:
            if os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass

        # بيانات الجلسة
        self.candle_count: int = 0
        self.open_trade: Optional[dict] = None       # الصفقة المفتوحة حالياً
        self.last_candle_events: list = []            # أحداث الشمعة الأخيرة (لربطها بالصفقة)
        self.trade_count: int = 0
        self.all_candles: list = []                   # لتصدير Canvas
        self.swing_history: list = []                 # لتصدير ZigZag
        self._seen_swing_keys: set = set()            # لتسريع البحث O(1)

        logger.info(f"✅ EventCaptureLayer initialized")
        logger.info(f"   → Candle Events  : {self.candle_events_path}")
        logger.info(f"   → Trade Causation: {self.trade_causation_path}")
        logger.info(f"   → Summary Log    : {self.summary_path}")

    # --------------------------------------------------------------------------
    def _serialize_event(self, ev) -> dict:
        """
        تحويل حدث من أي نوع (MarketStructureEvent أو dict) إلى dict قابل للتسلسل.

        Args:
            ev: الحدث الخام

        Returns:
            dict يحتوي نوع الحدث وتفاصيله
        """
        if isinstance(ev, dict):
            return {k: (str(v) if not isinstance(v, (str, int, float, bool, type(None))) else v)
                    for k, v in ev.items()}
        # MarketStructureEvent أو أي dataclass/object
        data = {}
        for attr in ["type", "direction", "description", "price", "timestamp", "confidence"]:
            val = getattr(ev, attr, None)
            if val is not None:
                data[attr] = str(val) if not isinstance(val, (str, int, float, bool)) else val
        return data

    # --------------------------------------------------------------------------
    def record_candle(
        self,
        timestamp: str,
        candle_idx: int,
        payload: dict,
        struct_events: list,
        sniper_events: list,
        ind_results: dict,
        council_verdict: Optional[dict],
        position_state: str,
    ) -> list:
        """
        تسجيل كل الأحداث المتعلقة بشمعة واحدة في JSONL.

        Args:
            timestamp: طابع الزمن للشمعة (ISO string)
            candle_idx: رقم الشمعة في المحاكاة
            payload: بيانات الشمعة (OHLCV)
            struct_events: الأحداث الهيكلية من Uranus (MSS / Swing)
            sniper_events: أحداث السنايبر (Sweep + Climax)
            ind_results: نتائج محرك SwingMACD V4
            council_verdict: قرار المجلس (direction, confidence)
            position_state: حالة المركز الحالية (NONE/LONG/SHORT)

        Returns:
            قائمة الأحداث المكتشفة لهذه الشمعة (للربط مع الصفقة لاحقاً)
        """
        self.candle_count += 1
        all_detected: list = []

        # 1. الأحداث الهيكلية (MSS، Change of Character، إلخ)
        for ev in (struct_events or []):
            s = self._serialize_event(ev)
            s["source"] = "URANUS_STRUCTURAL"
            all_detected.append(s)

        # 2. أحداث السنايبر (Sweep + Climax)
        for ev in (sniper_events or []):
            s = self._serialize_event(ev)
            s["source"] = "SNIPER_ENGINE"
            all_detected.append(s)

        # 3. حالة المؤشر من SwingMACD V4
        indicator_state: dict = {}
        if ind_results:
            # 🎨 التقاط كل القمم والقيعان المتاحة من نتائج المؤشر
            # ind_results قد تكون dict أو object
            swings = ind_results.get("swings", []) if isinstance(ind_results, dict) else getattr(ind_results, "swings", [])
            
            for s in swings:
                s_ts = s.get("timestamp") if isinstance(s, dict) else getattr(s, "timestamp", None)
                s_price = s.get("price", 0.0) if isinstance(s, dict) else getattr(s, "price", 0.0)
                s_type = s.get("type", "") if isinstance(s, dict) else getattr(s, "type", "")
                s_structure = s.get("structure") if isinstance(s, dict) else getattr(s, "structure", None)

                ts_ms = resolve_ts(s_ts)
                key = f"{ts_ms}_{round(float(s_price), 2)}"
                
                if key not in self._seen_swing_keys:
                    self._seen_swing_keys.add(key)
                    s_type_str = str(s_type).upper()
                    is_high = "HIGH" in s_type_str
                    self.swing_history.append({
                        "timestamp": ts_ms,
                        "price": float(s_price),
                        "type": "HIGH" if is_high else "LOW",
                        "label": s_structure if s_structure is not None else ("H" if is_high else "L"),
                        "color": "#ff3131" if is_high else "#39ff14"
                    })

            # استخراج محتوى الـ market_context بأمان
            ctx = ind_results.get("market_context") if isinstance(ind_results, dict) else getattr(ind_results, "market_context", None)
            if ctx:
                if isinstance(ctx, dict):
                    indicator_state = {
                        "trend"             : ctx.get("trend"),
                        "state"             : str(ctx.get("state")),
                        "bias"              : ctx.get("bias"),
                        "confidence"        : round(float(ctx.get("confidence", 0) or 0), 4),
                        "structure_strength": round(float(ctx.get("structure_strength", 0) or 0), 4),
                        "fatigue_index"     : round(float(ctx.get("fatigue_index", 0) or 0), 4),
                        "chord_warning"     : bool(ctx.get("chord_warning", False)),
                        "sovereign_alert"   : str(ctx.get("sovereign_alert", "")),
                        "efficiency"        : round(float(ctx.get("efficiency_score", 0) or 0), 4),
                        "retracement_ratio" : round(float(ctx.get("retracement_ratio", 0) or 0), 4),
                    }
                else:
                    indicator_state = {
                        "trend"             : getattr(ctx, "trend", None),
                        "state"             : str(getattr(ctx, "state", None)),
                        "bias"              : getattr(ctx, "bias", None),
                        "confidence"        : round(float(getattr(ctx, "confidence", 0) or 0), 4),
                        "structure_strength": round(float(getattr(ctx, "structure_strength", 0) or 0), 4),
                        "fatigue_index"     : round(float(getattr(ctx, "fatigue_index", 0) or 0), 4),
                        "chord_warning"     : bool(getattr(ctx, "chord_warning", False)),
                        "sovereign_alert"   : str(getattr(ctx, "sovereign_alert", "")),
                        "efficiency"        : round(float(getattr(ctx, "efficiency_score", 0) or 0), 4),
                        "retracement_ratio" : round(float(getattr(ctx, "retracement_ratio", 0) or 0), 4),
                    }
                
                # إضافة حالة المؤشر كحدث من نوع خاص
                all_detected.append({
                    "source"     : "SWINGMACD_V4",
                    "type"       : f"INDICATOR_{str(getattr(ctx, 'state', 'UNKNOWN')).upper()}",
                    "confidence" : indicator_state.get("confidence", 0),
                    "trend"      : indicator_state.get("trend"),
                    "bias"       : indicator_state.get("bias"),
                })

        # 4. قرار المجلس
        if council_verdict and council_verdict.get("direction") not in (None, "WAIT", "HOLD"):
            all_detected.append({
                "source"    : "COUNCIL",
                "type"      : f"COUNCIL_{council_verdict.get('direction', 'HOLD')}",
                "direction" : council_verdict.get("direction"),
                "confidence": round(float(council_verdict.get("confidence", 0) or 0), 4),
                "reason"    : council_verdict.get("reason", ""),
            })

        # بناء سجل الشمعة الكامل
        candle_record = {
            "candle_idx"      : candle_idx,
            "timestamp"       : resolve_ts(timestamp),
            "price"           : {
                "open"  : round(float(payload.get("open", 0)), 2),
                "high"  : round(float(payload.get("high", 0)), 2),
                "low"   : round(float(payload.get("low", 0)), 2),
                "close" : round(float(payload.get("close", 0)), 2),
                "volume": round(float(payload.get("volume", 0)), 2),
            },
            "detected_events" : all_detected,
            "event_count"     : len(all_detected),
            "indicator_state" : indicator_state,
            "council_verdict" : council_verdict or {},
            "position_state"  : position_state,
        }

        # الإضافة السيادية لبيانات Canvas
        self.all_candles.append({
            "timestamp": resolve_ts(timestamp),
            "open": candle_record["price"]["open"],
            "high": candle_record["price"]["high"],
            "low": candle_record["price"]["low"],
            "close": candle_record["price"]["close"],
            "volume": candle_record["price"]["volume"]
        })

        # كتابة السجل في JSONL
        with open(self.candle_events_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(candle_record, ensure_ascii=False) + "\n")

        # حفظ آخر شمعة لربطها بالصفقة
        self.last_candle_events = all_detected
        return all_detected

    # --------------------------------------------------------------------------
    def open_trade_record(
        self,
        trade_id: str,
        timestamp: str,
        entry_price: float,
        direction: str,
        qty: float,
        causation_events: list,
    ) -> None:
        """
        فتح سجل صفقة جديدة مع أسباب الدخول.

        Args:
            trade_id: معرّف الصفقة الفريد
            timestamp: وقت الدخول
            entry_price: سعر الدخول
            direction: اتجاه الصفقة (LONG / SHORT)
            qty: الكمية
            causation_events: الأحداث التي سببت الدخول
        """
        self.trade_count += 1
        self.open_trade = {
            "trade_id"          : trade_id,
            "entry_timestamp"   : timestamp,
            "entry_price"       : round(float(entry_price), 2),
            "direction"         : direction,
            "qty"               : round(float(qty), 6),
            "entry_events"      : causation_events,
        }
        logger.info(
            f"📥 [TRADE OPEN] {trade_id} | {direction} @ {entry_price:.2f} "
            f"| Entry Events: {len(causation_events)}"
        )

    # --------------------------------------------------------------------------
    def close_trade_record(
        self,
        timestamp: str,
        exit_price: float,
        exit_events: list,
        pnl: float,
    ) -> None:
        """
        إغلاق سجل الصفقة المفتوحة وتسجيل نتيجتها.

        Args:
            timestamp: وقت الخروج
            exit_price: سعر الخروج
            exit_events: الأحداث التي سببت الخروج
            pnl: الربح/الخسارة
        """
        if not self.open_trade:
            return

        outcome = "WIN" if pnl > 0 else ("LOSE" if pnl < 0 else "BREAK_EVEN")

        trade_record = {
            **self.open_trade,
            "exit_timestamp"    : timestamp,
            "exit_price"        : round(float(exit_price), 2),
            "pnl"               : round(float(pnl), 4),
            "outcome"           : outcome,
            "exit_events"       : exit_events,
            # ملخص مركّز لأسهل تحليل
            "entry_event_types" : [e.get("type", e.get("source", "?")) for e in self.open_trade.get("entry_events", [])],
            "exit_event_types"  : [e.get("type", e.get("source", "?")) for e in exit_events],
        }

        with open(self.trade_causation_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(trade_record, ensure_ascii=False) + "\n")

        # ملخص نصي
        with open(self.summary_path, "a", encoding="utf-8") as f:
            icon = "✅" if outcome == "WIN" else ("❌" if outcome == "LOSE" else "➖")
            f.write(
                f"\n{icon} [{trade_record['trade_id']}] {trade_record['direction']} | "
                f"Entry: {trade_record['entry_price']} @ {trade_record['entry_timestamp']}\n"
                f"   Exit : {trade_record['exit_price']} @ {trade_record['exit_timestamp']}\n"
                f"   PnL  : {pnl:+.4f} USDT | Outcome: {outcome}\n"
                f"   Entry Events [{len(trade_record['entry_event_types'])}]: "
                f"{', '.join(trade_record['entry_event_types'])}\n"
                f"   Exit  Events [{len(trade_record['exit_event_types'])}]: "
                f"{', '.join(trade_record['exit_event_types'])}\n"
            )

        logger.info(
            f"📤 [TRADE CLOSE] {self.open_trade['trade_id']} | "
            f"{outcome} | PnL: {pnl:+.4f} | Exit Events: {len(exit_events)}"
        )
        self.open_trade = None

    # --------------------------------------------------------------------------
    def write_session_summary(self, total_candles: int, trade_count: int) -> None:
        """
        كتابة ملخص الجلسة الكامل في نهاية المحاكاة.

        Args:
            total_candles: إجمالي الشمعات التي تمت معالجتها
            trade_count: إجمالي الصفقات
        """
        with open(self.summary_path, "a", encoding="utf-8") as f:
            f.write(
                f"\n{'='*60}\n"
                f"📊 SESSION SUMMARY\n"
                f"{'='*60}\n"
                f"Total Candles Processed : {total_candles}\n"
                f"Total Trades            : {trade_count}\n"
                f"Candle Events File      : {self.candle_events_path}\n"
                f"Trade Causation File    : {self.trade_causation_path}\n"
                f"{'='*60}\n"
            )
        logger.info(f"📊 Session summary written to: {self.summary_path}")

    # --------------------------------------------------------------------------
    def sync_jsonl_to_db(self, recorder) -> None:
        """
        مزامنة البيانات من ملفات JSONL إلى قاعدة البيانات دفعة واحدة.
        يعتمد على قراءة التداولات والشموع التي تحتوي قرارات مجلس لاستخراج البيانات.
        """
        if not self.deferred_db_sync or not recorder:
            return
            
        import sqlite3
        import time
        t0 = time.time()
        logger.info(f"💾 صب بيانات المحكمة في قاعدة البيانات (Deferred Sync)...")
        
        # ربط رقم الصفقة بمعرف القضية لسهولة التتبع  (اختياري ولكن مفيد للتوافق)
        session_inserts = []
        votes_inserts = []
        
        if os.path.exists(self.candle_events_path):
            with open(self.candle_events_path, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        c = json.loads(line)
                        v = c.get("council_verdict")
                        
                        # إذا كان هناك قرار فعلي بالدخول أو الخروج
                        if v and v.get("direction") and v.get("direction") not in ["WAIT", "HOLD"]:
                            # إعداد الجلسة
                            session_id = f"S-{resolve_ts(c['timestamp'])}"
                            action = v.get("direction")
                            score = v.get("confidence", 0)
                            details = v.get("reason", "")
                            
                            session_inserts.append((session_id, str(c['timestamp']), "BTCUSDT", action, float(score), details, None, None, None))
                            
                            # محاولة استخراج الأصوات إن وجدت في السجل
                            raw_votes = c.get("votes", [])  # لم نكن نسجلها للأسف في السجل الحالي، سنفترض صوتاً واحداً بناءً على القرار
                            # حيلة سيادية: إنشاء صوت افتراضي للقاضي بناءً على القرار لأننا لم نسجل الـ votes القادمة من council
                            # لمعالجة المعمارية بدقة، يجب أن نضيف "votes" لـ struct JSONL في المستقبل.
                            votes_inserts.append((
                                session_id,
                                "Virtual_Council_Voice",
                                action,
                                float(score),
                                details,
                                session_id,
                                str(c['timestamp']),
                                "Deferred_Sync",
                                c["price"]["close"],
                                None,
                                None
                            ))
                    except Exception as e:
                        pass
        
        if not session_inserts:
             logger.warning("No court decisions found to sync.")
             return

        # التنفيذ الشامل السريع
        try:
            with sqlite3.connect(recorder.db_path) as conn:
                # Sessions
                conn.executemany('''INSERT OR IGNORE INTO sessions 
                                 (id, timestamp, symbol, final_action, final_score, consensus_details,
                                  trigger_type, trigger_data, time_since_event)
                                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', session_inserts)
                # Votes
                conn.executemany('''INSERT INTO votes (session_id, judge_name, direction, confidence, reason, 
                                                 verdict_id, timestamp, signature, entry_price, stop_loss, take_profit)
                             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', votes_inserts)
                conn.commit()
                
            t1 = time.time()
            logger.info(f"✅ اكتمل ترحيل {len(session_inserts)} قرار محكمة خلال {t1-t0:.2f} ثانية.")
        except Exception as e:
             logger.error(f"❌ فشل المزامنة المؤجلة لقاعدة المحكمة: {e}")

# ==============================================================================
# 🧹 Zero-State Reset (نسخة مستقلة)
# ==============================================================================
def zero_state_reset_events(project_root: str, target_dir: str) -> None:
    """
    تنظيف الملفات القديمة الخاصة بهذا السكريبت فقط في المجلد المستهدف.
    """
    logger.info(f"🧹 [ZERO-STATE] Purging old files in {target_dir}...")
    logs_to_clear = [
        os.path.join(target_dir, "reign_flashback_all_events.log"),
        os.path.join(target_dir, "flashback_candle_events.jsonl"),
        os.path.join(target_dir, "flashback_trade_causation.jsonl"),
        os.path.join(target_dir, "flashback_all_events_summary.log"),
        os.path.join(target_dir, "flashback_cognition_events.log"),
        os.path.join(target_dir, "flashback_trades.log"),
        os.path.join(target_dir, "flashback_cognition.log"),
        os.path.join(target_dir, "simulator_event_transparency.db"),
        os.path.join(target_dir, "audit_event_transparency.db"),
    ]
    for l in logs_to_clear:
        if os.path.exists(l):
            try:
                os.remove(l)
                logger.info(f"   - Removed: {os.path.basename(l)}")
            except Exception:
                pass


# ==============================================================================
# 🕐 Timestamp Resolver (مستقل عن الملف الأصلي)
# ==============================================================================
def resolve_ts(ts_raw) -> int:
    """
    تحويل أي صيغة timestamp إلى milliseconds.

    Args:
        ts_raw: الطابع الزمني الخام بأي صيغة

    Returns:
        int: الطابع الزمني بالميلي ثانية
    """
    if not ts_raw:
        return int(time.time() * 1000)
    try:
        if str(ts_raw).isdigit() and int(ts_raw) > 1e11:
            return int(ts_raw)
        if str(ts_raw).isdigit() and int(ts_raw) > 1e8:
            return int(float(ts_raw) * 1000)
        dt = pd.to_datetime(ts_raw)
        return int(dt.timestamp() * 1000)
    except Exception:
        return int(time.time() * 1000)


# ==============================================================================
# 📡 WebSocket Broadcast Layer
# ==============================================================================
_ws_clients = set()

async def _ws_handler(websocket):
    """استقبال اتصال عميل جديد وإبقائه مفتوحاً."""
    _ws_clients.add(websocket)
    try:
        # Handshake — يُخبر الـ Frontend بالوضع
        await websocket.send(json.dumps({
            "type":       "SYSTEM",
            "mode":       "FLASHBACK",
            "jsonl_path": "/flashback_launcher/flashback_candle_events.jsonl"
        }, ensure_ascii=False))
        await websocket.wait_closed()
    finally:
        _ws_clients.discard(websocket)

async def _broadcast(data: dict):
    """بث البيانات لجميع العملاء المتصلين."""
    if not _ws_clients:
        return
    msg = json.dumps(data, ensure_ascii=False, default=str)
    await asyncio.gather(
        *[c.send(msg) for c in list(_ws_clients)],
        return_exceptions=True
    )

# ==============================================================================
# 🚀 MAIN FUNCTION
# ==============================================================================
async def generate_event_transparency_report() -> None:
    """
    تشغيل المحاكاة الكاملة مع تسجيل شامل لكل الأحداث.
    مطابق منطقياً للملف الأصلي مع إضافة EventCaptureLayer فقط.
    """
    logger.info("\n" + "="*80)
    logger.info("📊⚡ SOVEREIGN EVENT TRANSPARENCY REPORT - ALL CANDLE EVENTS CAPTURE")
    logger.info("="*80)

    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    
    # 🎯 تخصيص مسار الحفظ الجديد (Target Directory)
    target_dir = os.path.join(project_root, "data", "court_flashback", "3")
    os.makedirs(target_dir, exist_ok=True)
    
    # تحويل log_dir ليشير إلى المجلد المخصص
    log_dir = target_dir
    
    # 🧹 تنظيف المخرجات القديمة في المجلد المخصص
    zero_state_reset_events(project_root, target_dir)

    # 🏛️ تهيئة طبقة التقاط الأحداث في المجلد المخصص مع تفعيل المزامنة المؤجلة
    capture = EventCaptureLayer(output_dir=target_dir, deferred_db_sync=True)

    # ──────────────────────────────────────────────
    # INFRASTRUCTURE (مطابق للملف الأصلي)
    # ──────────────────────────────────────────────
    bus = MessageBus()
    karma_path = os.path.join(project_root, "data", "karma_ledger_events_transparency.json")
    karma = KarmaLedger(storage_path=karma_path)

    # from src.strategies.active.Judge_Sovereign_V4_Supreme_V4_Pure import Strategy_Judge_Sovereign_V4_Pure
    # from src.strategies.active.Judge_IctMidnight import Judge_IctMidnight
    # from src.strategies.active.Judge_Sovereign_V4_Supreme_V4 import Strategy_Judge_Sovereign_V4_Supreme 
    from src.strategies.active.Judge_Sovereign_V4_Supreme_V6_gates import Strategy_Judge_Sovereign_V6_gates

    # judge_agent = Strategy_Judge_Sovereign_V4_Supreme_V4_Pure("Judge_Sovereign_V4_Supreme_V4_Pure", bus)
    # await judge_agent.setup()
    # judge_agent.weight = 100.0

    ict_judge = Strategy_Judge_Sovereign_V6_gates(bus)
    await ict_judge.setup()
    ict_judge.weight = 100.0

    judges = [ict_judge]

    db_dir = target_dir
    os.makedirs(db_dir, exist_ok=True)

    simulator_db_path = os.path.join(db_dir, "simulator_event_transparency.db")
    if os.path.exists(simulator_db_path):
        try:
            os.remove(simulator_db_path)
        except Exception:
            pass

    simulator = SovereignExchange("Simulator_Events", "V1.0", bus, initial_balance=100000.0, silent_mode=False, deferred_db_recording=True)
    simulator.db_path = simulator_db_path
    simulator._init_db()
    await simulator.reset(initial_usdt=100000.0)

    gate = SovereignGate(bus, None, simulator, mode="DEMO", leverage=10.0)
    recorder_path = os.path.join(db_dir, "audit_event_transparency.db")
    if os.path.exists(recorder_path):
        try:
            os.remove(recorder_path)
        except Exception:
            pass

    recorder = JudicialRecorderDB(db_path=recorder_path)
    # 🛑 إيقاف التسجيل اللحظي للمحكمة عبر تمرير (recorder=None) أثناء المحاكاة. سيتم التسجيل المؤجل لاحقاً.
    council = CouncilSession(judges, None, karma, bus=bus, recorder=None)

    cog_log_path = os.path.join(target_dir, "flashback_cognition_events.log")
    if os.path.exists(cog_log_path):
        os.remove(cog_log_path)
    archivist = CognitionArchivist(bus, log_path=cog_log_path)
    await archivist.start()

    uranus = UranusLibrary()
    indicator_engine = SwingMACD_Sovereign_V4()

    # ──────────────────────────────────────────────
    # DATA LOADING (مطابق للملف الأصلي)
    # ──────────────────────────────────────────────
    symbol = "BTCUSDT"
    timeframe = "15m"

    data_path = os.path.join(project_root, "data", "flashback_data_15m.csv")
    if not os.path.exists(data_path):
        logger.error(f"❌ Data file not found: {data_path}")
        return

    df_raw = pd.read_csv(data_path)
    if "timestamp" not in df_raw.columns and "time" in df_raw.columns:
        df_raw["timestamp"] = pd.to_datetime(df_raw["time"]).astype(int) // 10**6

    if "timestamp" in df_raw.columns:
        df_raw["timestamp"] = pd.to_datetime(df_raw["timestamp"], unit="ms")
        df_raw.set_index("timestamp", inplace=True)

    data_df = df_raw.copy()
    total_len = len(data_df)
    warmup_size = 200
    start_idx = warmup_size
    end_idx = total_len - 1

    warmup_df = data_df.iloc[:start_idx].tail(warmup_size)
    simulation_df = data_df.iloc[start_idx:end_idx + 1]

    logger.info(f"📊 Simulation candles: {len(simulation_df)}")

    # ──────────────────────────────────────────────
    # GOVERNOR (مطابق للملف الأصلي - توجيه للمجلد المخصص)
    # ──────────────────────────────────────────────
    trades_log = os.path.join(target_dir, "flashback_trades.log")
    cognition_log = os.path.join(target_dir, "flashback_cognition.log")
    governor = SovereignGovernor(trades_log, cognition_log)

    # ──────────────────────────────────────────────
    # TRACKING VARIABLES
    # ──────────────────────────────────────────────
    backtest_now_ms: int = 0
    case_id_counter: int = 0
    candle_idx: int = 0
    trade_events: list = []
    equity_history: list = []
    
    # ⏱️ PROFILING STATS
    profiling_stats = {
        "sniper": 0.0,
        "uranus": 0.0,
        "judges": 0.0,
        "indicator": 0.0,
        "governor": 0.0,
        "council": 0.0,
        "record_events": 0.0,
        "guardian": 0.0,
        "execution": 0.0
    }

    # ===========================================================================
    # 🔥 SOVEREIGN TRIGGER WITH EVENT CAPTURE
    # الدالة الرئيسية - مطابقة للأصلي + EventCaptureLayer
    # ===========================================================================
    async def sovereign_trigger_with_events(payload: dict) -> None:
        """
        معالجة شمعة واحدة مع التقاط كل الأحداث.

        Args:
            payload: بيانات الشمعة (OHLCV + symbol + timeframe + timestamp)
        """
        nonlocal backtest_now_ms, case_id_counter, candle_idx, profiling_stats
        
        import time
        t_start = time.time()

        candle_idx += 1
        ts_raw = payload.get("timestamp") or payload.get("time")
        price = payload.get("close")
        ts_ms = resolve_ts(ts_raw)
        backtest_now_ms = ts_ms

        # ── 1. SNIPER SWEEP CHECK ──────────────────────────────────────────────
        sniper_events: list = []
        current_idx = len(warehouse.buffers.get(f"{symbol}_{timeframe}", []))
        df_uranus = warehouse.get_df(symbol, timeframe)

        if current_idx > 30 and df_uranus is not None and len(df_uranus) > 30:
            lookback = 30
            recent_low = df_uranus["low"].iloc[-lookback:-1].min()
            recent_high = df_uranus["high"].iloc[-lookback:-1].max()
            current_low = payload["low"]
            current_high = payload["high"]
            current_close = payload["close"]
            current_vol = payload["volume"]
            avg_vol = df_uranus["volume"].iloc[-20:].mean()
            is_climax = current_vol > (avg_vol * 1.5)

            if current_low < recent_low and current_close > recent_low and is_climax:
                sniper_events.append({
                    "type"       : "SNIPER_SWEEP_UP",
                    "direction"  : "UP",
                    "description": "Underground Bullish Sweep + Volume Climax",
                    "price"      : float(current_low),
                    "climax_ratio": round(float(current_vol / avg_vol), 2) if avg_vol > 0 else 0,
                })

            if current_high > recent_high and current_close < recent_high and is_climax:
                sniper_events.append({
                    "type"       : "SNIPER_SWEEP_DOWN",
                    "direction"  : "DOWN",
                    "description": "Underground Bearish Sweep + Volume Climax",
                    "price"      : float(current_high),
                    "climax_ratio": round(float(current_vol / avg_vol), 2) if avg_vol > 0 else 0,
                })

        t_sniper = time.time()
        profiling_stats["sniper"] += (t_sniper - t_start)

        # ── 2. URANUS STRUCTURAL EVENTS ───────────────────────────────────────
        uranus.swing_len = 5
        struct_events = (
            uranus.process_candle(df_uranus, current_idx - 1)
            if (df_uranus is not None and current_idx > 10)
            else []
        )
        
        # 🔗 Sovereignty Bridge: ضخ أحداث الهيكل (BOS, MSS, FVG) إلى المخزن ليراها القاضي
        if struct_events:
            print(f"🔥 URANUS DETECTED EVENTS: {struct_events}") # <-- أضف هذا السطر فقط
            from src.court2.event_types import CourtEvent, EventType
            for sev in struct_events:
                if hasattr(sev, 'type'):
                    # ترجمة أنواع أورانوس إلى لغة المحكمة (CourtEvent Enums)
                    evt_type_val = None
                    if evt_type_val is None and hasattr(sev, 'direction'):
                        if sev.direction == "UP" and sev.type in ["BOS", "MSS"]:
                            evt_type_val = EventType.STRUCTURE_BREAK_BULL
                        elif sev.direction == "DOWN" and sev.type in ["BOS", "MSS"]:
                            evt_type_val = EventType.STRUCTURE_BREAK_BEAR
                            
                    if evt_type_val:
                        warehouse.add_event(CourtEvent(
                            symbol=symbol,
                            event_type=evt_type_val,
                            price=sev.level if hasattr(sev, 'level') else row["close"],
                            timestamp=pd.to_datetime(ts_raw),
                            metadata={
                                "direction": sev.direction if hasattr(sev, 'direction') else "UNKNOWN",
                                "uranus_type": sev.type
                            }
                        ))
                elif hasattr(sev, 'id') and hasattr(sev, 'type'):
                    # هذا منطقة Zone (إما FVG أو OB)
                    zone_str = str(sev.type) if hasattr(sev.type, 'value') else str(sev.type)
                    metadata_zone = {
                        "type": zone_str,
                        "subtype": sev.subtype if hasattr(sev, 'subtype') else "UNKNOWN",
                        "top": sev.top, 
                        "bottom": sev.bottom
                    }
                    
                    warehouse.add_event(CourtEvent(
                        symbol=symbol, 
                        event_type=EventType.ORDER_BLOCK, # نعتبر كل المناطق مبدئياً ORDER_BLOCK في المخزن
                        price=sev.top, 
                        timestamp=pd.to_datetime(ts_raw), 
                        metadata=metadata_zone
                    ))
                        
        t_uranus = time.time()
        profiling_stats["uranus"] += (t_uranus - t_sniper)

        # ── تحديث Warehouse ───────────────────────────────────────────────────
        warehouse.update_candle(payload)

        # ── 3. POSITION CHECK ─────────────────────────────────────────────────
        current_pos = simulator.get_position(symbol)
        v2_pos = (
            {
                "side"        : current_pos.get("side", "NONE"),
                "amount"      : current_pos.get("amount", 0.0),
                "entry_price" : current_pos.get("entry_price", 0.0),
            }
            if current_pos
            else {"side": "NONE", "amount": 0.0, "entry_price": 0.0}
        )
        current_side = v2_pos.get("side", "NONE")

        # ── 4. JUDGES SYNC ────────────────────────────────────────────────────
        t_pre_judges = time.time()
        from src.core.bus import ArenaEvent
        df_for_judges = df_uranus.iloc[:current_idx] if df_uranus is not None else pd.DataFrame()
        payload["df"] = df_for_judges
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Chronos_Events")

        await simulator.on_ohlcv_update(event)
        for j in judges:
            if hasattr(j, "on_market_ohlcv_sync"):
                await j.on_market_ohlcv_sync(event)
                
        t_judges = time.time()
        profiling_stats["judges"] += (t_judges - t_pre_judges)

        # ── 5. INDICATOR STATE ────────────────────────────────────────────────
        ind_results = {}
        if df_uranus is not None and len(df_uranus) > 10:
            # ⚡ Sovereign Optimization: إرسال 100 شمعة فقط للمحرك لتقليل زمن الحساب
            window_df_ind = df_uranus.iloc[max(0, current_idx - 100):current_idx]
            ind_results = indicator_engine.calculate(
                window_df_ind, include_waves=True, output_format="dataclass",
                skip_history=True  # ⚡ تجاهل الـ HISTORICAL SCAN - نحتاج فقط آخر context
            )
            
        t_indicator = time.time()
        profiling_stats["indicator"] += (t_indicator - t_judges)

        # ── 6. GOVERNOR UPDATE ────────────────────────────────────────────────
        results_v4 = ind_results.get("dataclass", ind_results)
        swings_v4 = results_v4.get("swings", []) if isinstance(results_v4, dict) else []
        governor.evaluate_market_consciousness({"instability": 0.1}, swings_v4)

        equity_history.append(simulator.get_total_equity())
        
        t_governor = time.time()
        profiling_stats["governor"] += (t_governor - t_indicator)

        # ── 7. COUNCIL CONVENE ────────────────────────────────────────────────
        await council.convene(
            {symbol: price},
            position=v2_pos,
            governor_state=governor.state.regime.name,
            ind_results=ind_results  # 🔥 SOVEREIGN FIX: Pass results to judges
        )

        # ── 8. BUILD COUNCIL VERDICT ──────────────────────────────────────────
        council_verdict: Optional[dict] = None
        votes_count = len(council.last_votes) if hasattr(council, "last_votes") else 0

        if votes_count > 0:
            case_id_counter += 1
            from src.court2.mizan import decide
            direction, confidence, sc = decide(council.last_votes)

            # تجميع أسباب القضاة
            judge_reasons = []
            for v in council.last_votes:
                justification = v.justification if hasattr(v, "justification") else str(v)
                judge_reasons.append(str(justification) if justification is not None else "")

            council_verdict = {
                "direction" : direction,
                "confidence": round(float(confidence), 4),
                "reason"    : " | ".join(judge_reasons) if judge_reasons else "",
                "case_id"   : case_id_counter,
            }
            
        t_council = time.time()
        profiling_stats["council"] += (t_council - t_governor)

        # ── 9. 🏛️ RECORD CANDLE EVENTS (الخطوة الأهم) ────────────────────────
        candle_detected_events = capture.record_candle(
            timestamp      = str(ts_raw),
            candle_idx     = candle_idx,
            payload        = payload,
            struct_events  = struct_events,
            sniper_events  = sniper_events,
            ind_results    = ind_results,
            council_verdict= council_verdict,
            position_state = current_side,
        )
        
        t_record = time.time()
        profiling_stats["record_events"] += (t_record - t_council)

        # ── 10. GUARDIAN EXIT CHECKS (مطابق للأصلي) ──────────────────────────
        if current_side != "NONE" and council_verdict:
            entry_p = v2_pos.get("entry_price", 0.0)
            is_in_profit = (
                (current_side == "LONG" and price > entry_p) or
                (current_side == "SHORT" and price < entry_p)
            )
            should_exit = False
            exit_reason = ""

            if not is_in_profit:
                for sev in sniper_events:
                    if (
                        (current_side == "LONG" and sev.get("direction") == "DOWN") or
                        (current_side == "SHORT" and sev.get("direction") == "UP")
                    ):
                        should_exit, exit_reason = True, f"RESCUE_SWEEP: {sev.get('description','')}"
                        break

                if not should_exit:
                    for sev in struct_events:
                        if isinstance(sev, MarketStructureEvent) and sev.type == "MSS":
                            if (
                                (current_side == "LONG" and sev.direction == "DOWN") or
                                (current_side == "SHORT" and sev.direction == "UP")
                            ):
                                should_exit, exit_reason = True, f"RESCUE_MSS: {getattr(sev,'description','')}"
                                break

            if should_exit:
                logger.info(f"   [🛡️ GUARDIAN EXIT] {exit_reason} @ {price}")
                # حساب PnL تقريبي للخروج الطارئ
                entry_p_val = float(v2_pos.get("entry_price", price))
                amount = float(v2_pos.get("amount", 0.0))
                raw_pnl = (price - entry_p_val) * amount if current_side == "LONG" else (entry_p_val - price) * amount
                capture.close_trade_record(
                    timestamp  = str(ts_raw),
                    exit_price = float(price),
                    exit_events= candle_detected_events,
                    pnl        = raw_pnl,
                )
                await simulator.create_order(
                    symbol=symbol, side="EXIT", type="MARKET",
                    amount=v2_pos.get("amount", 0.0)
                )
                trade_events.append({
                    "timestamp": backtest_now_ms, "action": "EXIT",
                    "price": price, "size": v2_pos.get("amount", 0.0),
                    "guardian": True, "reason": exit_reason,
                })
                
                profiling_stats["guardian"] += (time.time() - t_record)
                return
                
        t_guardian = time.time()
        profiling_stats["guardian"] += (t_guardian - t_record)

        # ── 11. EXECUTE COUNCIL VERDICT ───────────────────────────────────────
        if council_verdict:
            direction = council_verdict.get("direction")
            conf = council_verdict.get("confidence", 0.0)

            if direction in ["BUY", "SELL", "EXIT"] and conf >= 0.01:
                # Position Guard
                if direction == "EXIT" and current_side == "NONE":
                    return
                if (direction == "BUY" and current_side == "LONG") or \
                   (direction == "SELL" and current_side == "SHORT"):
                    return

                # Governor Gate
                if direction in ["BUY", "SELL"]:
                    if not governor.is_participation_allowed("Sovereign_V4_Supreme"):
                        logger.info(f"[🏛️ GOVERNOR] BLOCK: {governor.state.regime.name}")
                        return

                # Calculate Qty
                risk_mult = governor.get_risk_multiplier()
                equity = simulator.get_total_equity()
                leveraged_usdt = equity * 0.2 * 5.0 * risk_mult
                qty = leveraged_usdt / float(price)

                order_side = "LONG" if direction == "BUY" else ("SHORT" if direction == "SELL" else "EXIT")

                # ────────────────────────────────────────────────────────────
                # 🔥 ENTRY EVENT: إذا كانت صفقة جديدة → سجّل أسباب الدخول
                # ────────────────────────────────────────────────────────────
                if direction in ["BUY", "SELL"] and current_side == "NONE":
                    trade_id = f"T{capture.trade_count + 1:04d}"
                    capture.open_trade_record(
                        trade_id        = trade_id,
                        timestamp       = str(ts_raw),
                        entry_price     = float(price),
                        direction       = order_side,
                        qty             = qty,
                        causation_events= candle_detected_events,
                    )

                # تنفيذ الأمر
                order_result = await simulator.create_order(
                    symbol=symbol, side=order_side, type="MARKET",
                    amount=qty if direction != "EXIT" else v2_pos.get("amount", 0.0)
                )

                # ────────────────────────────────────────────────────────────
                # 🔥 EXIT EVENT: إذا كان خروج → حساب PnL وإغلاق السجل
                # ────────────────────────────────────────────────────────────
                if direction == "EXIT" and capture.open_trade:
                    entry_p_val = capture.open_trade["entry_price"]
                    amount_val = capture.open_trade["qty"]
                    trade_dir = capture.open_trade["direction"]
                    raw_pnl = (
                        (float(price) - entry_p_val) * amount_val
                        if trade_dir == "LONG"
                        else (entry_p_val - float(price)) * amount_val
                    )
                    capture.close_trade_record(
                        timestamp  = str(ts_raw),
                        exit_price = float(price),
                        exit_events= candle_detected_events,
                        pnl        = raw_pnl,
                    )

                # تسجيل حدث التداول للرسم
                if order_result and "order_id" in order_result:
                    amount_to_record = qty if direction != "EXIT" else v2_pos.get("amount", 0.0)
                    trade_events.append({
                        "timestamp": backtest_now_ms,
                        "action"   : order_side,
                        "price"    : float(price),
                        "size"     : float(amount_to_record),
                    })
                    
        profiling_stats["execution"] += (time.time() - t_guardian)

    # ──────────────────────────────────────────────
    # 🚀 SIMULATION START & WS SERVER
    # ──────────────────────────────────────────────
    # Start WebSocket Server before warmup to allow frontend to capture historical data
    WS_PORT = 8766
    await websockets.serve(_ws_handler, "localhost", WS_PORT)
    logger.info(f"📡 Flashback WS Server → ws://localhost:{WS_PORT}")

    # ──────────────────────────────────────────────
    # 🧬 WARMUP
    # ──────────────────────────────────────────────
    logger.info(f"🧬 Warming up Warehouse with {len(warmup_df)} prior candles...")
    for ts, row in warmup_df.iterrows():
        payload = {
            "symbol": symbol, "timeframe": timeframe,
            "timestamp": ts.isoformat(),
            "open": row["open"], "high": row["high"],
            "low": row["low"], "close": row["close"], "volume": row["volume"],
            "is_warmup": True  # Mark as warmup
        }
        warehouse.update_candle(payload)
        await _broadcast(payload) # 📡 Broadcast to fill frontend chart
        
        from src.core.bus import ArenaEvent
        ev = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Warmup_Events")
        for j in judges:
            if hasattr(j, "on_market_ohlcv_sync"):
                await j.on_market_ohlcv_sync(ev)

    # ──────────────────────────────────────────────
    # 🚀 SIMULATION LOOP
    # ──────────────────────────────────────────────
    logger.info(f"\n🚀 SIMULATION ENGAGE — Event Transparency Mode")
    
    tasks = [asyncio.create_task(bus.start()), asyncio.create_task(simulator.run())]
    for j in judges:
        if hasattr(j, "run"):
            tasks.append(asyncio.create_task(j.run()))

    for ts, row in tqdm(simulation_df.iterrows(), total=len(simulation_df), desc="📊 Candles"):
        payload = {
            "symbol": symbol, "timeframe": timeframe,
            "timestamp": ts.isoformat(),
            "open": row["open"], "high": row["high"],
            "low": row["low"], "close": row["close"], "volume": row["volume"],
        }
        await sovereign_trigger_with_events(payload)
        await _broadcast(payload)
        
        if SIMULATION_DELAY_SEC > 0:
            await asyncio.sleep(SIMULATION_DELAY_SEC)

    # ──────────────────────────────────────────────
    # 📊 FINAL SUMMARY
    # ──────────────────────────────────────────────
    final_equity = simulator.get_total_equity()
    pnl = final_equity - 100000.0
    pnl_pct = (pnl / 100000.0) * 100

    # ──────────────────────────────────────────────
    # 💾 FLUSH DEFERRED DATA TO DATABASES
    # ──────────────────────────────────────────────
    logger.info("\n" + "="*80)
    logger.info("💾 INITIATING DEFERRED DATABASE SYNC...")
    logger.info("="*80)
    
    # 1. صب بيانات المحاكي (Orders, Positions, Balances)
    simulator.flush_deferred_data()
    
    # 2. صب بيانات المحكمة والأحداث (Sessions, Votes)
    capture.sync_jsonl_to_db(recorder)

    capture.write_session_summary(
        total_candles=candle_idx,
        trade_count=capture.trade_count,
    )

    logger.info("\n" + "="*80)
    logger.info("✅ EVENT TRANSPARENCY SIMULATION COMPLETE")
    logger.info("="*80)
    logger.info(f"   💰 Final Equity  : ${final_equity:.2f}")
    logger.info(f"   📈 PnL           : {pnl:+.2f} USDT ({pnl_pct:+.2f}%)")
    logger.info(f"   📊 Candles       : {candle_idx}")
    logger.info(f"   🔄 Trades        : {capture.trade_count}")
    logger.info(f"\n   📁 OUTPUT FILES:")
    logger.info(f"   → Candle Events  : {capture.candle_events_path}")
    logger.info(f"   → Trade Causation: {capture.trade_causation_path}")
    logger.info(f"   → Summary        : {capture.summary_path}")
    logger.info("="*80)
    
    logger.info("\n" + "="*80)
    logger.info("⏱️ EXECUTION SPEED PROFILING STATS")
    logger.info("="*80)
    total_prof_time = sum(profiling_stats.values())
    for k, v in profiling_stats.items():
        pct = (v / total_prof_time * 100) if total_prof_time > 0 else 0
        logger.info(f"   {k:15s}: {v:6.2f} seconds ({pct:5.2f}%)")
    logger.info(f"   TOTAL COMPUTATION: {total_prof_time:6.2f} seconds")
    logger.info("="*80)

    # ──────────────────────────────────────────────
    # 🎨 HTML CANVAS EXPORT (Sovereign Visual Pro)
    # ──────────────────────────────────────────────
    await export_to_standalone_canvas(capture, project_root, symbol, final_equity, pnl, pnl_pct)


async def export_to_standalone_canvas(capture, project_root, symbol, final_bal, pnl, pnl_pct):
    """
    تحويل بيانات المحاكاة إلى تقرير HTML بصرى تفاعلي (Standalone Canvas).
    """
    logger.info("\n🎨 Generating Standalone HTML Canvas...")
    
    # 1. تجهيز المسارات
    template_path = os.path.join(project_root, "src", "web", "templates", "canvas_pro.html")
    if not os.path.exists(template_path):
        logger.error(f"❌ Canvas Template not found at: {template_path}")
        return

    # 2. قراءة القالب
    with open(template_path, 'r', encoding='utf-8') as f:
        html_template = f.read()

    # 3. تحويل الصفقات لتناسب Canvas
    mapped_trades = []
    if os.path.exists(capture.trade_causation_path):
        with open(capture.trade_causation_path, 'r', encoding='utf-8') as f:
            for line in f:
                t = json.loads(line)
                # Entry
                mapped_trades.append({
                    "timestamp": resolve_ts(t['entry_timestamp']),
                    "price": float(t['entry_price']),
                    "action": "BUY" if t['direction'] == "LONG" else "SELL",
                    "case_id": t['trade_id']
                })
                # Exit
                mapped_trades.append({
                    "timestamp": resolve_ts(t['exit_timestamp']),
                    "price": float(t['exit_price']),
                    "action": "EXIT",
                    "case_id": t['trade_id']
                })

    # 4. تحويل قرارات القضاة (من ملف الأحداث)
    judgment_history = []
    if os.path.exists(capture.candle_events_path):
        with open(capture.candle_events_path, 'r', encoding='utf-8') as f:
            for line in f:
                c = json.loads(line)
                if c.get("council_verdict") and c["council_verdict"].get("direction") not in (None, "WAIT", "HOLD"):
                    judgment_history.append({
                        "timestamp": resolve_ts(c["timestamp"]),
                        "decision": c["council_verdict"].get("direction"),
                        "confidence": c["council_verdict"].get("confidence", 0),
                        "reason": c["council_verdict"].get("reason", "")
                    })

    # 5. منطق الحقن البصري (Standalone Datafeed)
    standalone_datafeed = f"""
        // 🔒 STANDALONE DATA - INJECTED BY SOVEREIGN EXPORT ENGINE
        window.SOVEREIGN_CANDLE_DATA = {json.dumps(capture.all_candles)};
        window.SOVEREIGN_TRADE_EVENTS = {json.dumps(mapped_trades)};
        window.SOVEREIGN_SWINGS_DATA = {json.dumps(capture.swing_history)};
        window.SOVEREIGN_JUDGMENTS = {json.dumps(judgment_history)};
        window.SOVEREIGN_METRICS = {{
            "initial_balance": 100000.0,
            "final_balance": {final_bal},
            "pnl": {pnl},
            "pnl_pct": {pnl_pct},
            "trades_count": {capture.trade_count}
        }};
        window.SOVEREIGN_RANGE_BOXES = [];
        window.SOVEREIGN_STRUCTURAL_LINES = [];
        window.SOVEREIGN_GOVERNOR_HISTORY = [];
        
        // --- OVERRIDE SYSTEM FUNCTIONS ---
        window.updateHUD = function() {{
            const m = SOVEREIGN_METRICS;
            if(document.getElementById('hud-balance')) document.getElementById('hud-balance').innerText = '$' + m.final_balance.toLocaleString();
            if(document.getElementById('hud-status')) {{
                document.getElementById('hud-status').innerText = 'PnL: ' + (m.pnl >= 0 ? '+' : '') + '$' + m.pnl.toFixed(2) + ' (' + m.pnl_pct.toFixed(2) + '%)';
                document.getElementById('hud-status').style.color = m.pnl >= 0 ? '#39ff14' : '#ff3131';
            }}
        }};

        window.injectSovereignWaves = function() {{
            const chart = sovereignInternalChart;
            if (!chart || !SOVEREIGN_SWINGS_DATA.length) return;
            const points = SOVEREIGN_SWINGS_DATA.map(s => ({{ timestamp: s.timestamp, value: s.price }}));
            chart.createOverlay({{
                name: 'sovereignWaves',
                id: 'sovereign_zigzag_main',
                groupId: 'sovereign_waves',
                points: points,
                extendData: SOVEREIGN_SWINGS_DATA,
                visible: true,
                zLevel: 999
            }});
        }};

        window.injectSovereignDecisions = function() {{
            const chart = sovereignInternalChart;
            if (!chart || !SOVEREIGN_TRADE_EVENTS.length) return;
            
            klinecharts.registerOverlay({{
                name: 'sovereignDecisions',
                needDefaultPointFigure: false,
                createPointFigures: ({{ overlay, coordinates }}) => {{
                    const figures = [];
                    const decisions = overlay.extendData || [];
                    for (let i = 0; i < coordinates.length; i++) {{
                        const d = decisions[i] || {{}};
                        const coord = coordinates[i];
                        const isBuy = d.action === 'BUY';
                        const isSell = d.action === 'SELL';
                        const color = isBuy ? '#39ff14' : (isSell ? '#ff3131' : '#ffea00');
                        const label = isBuy ? 'LONG' : (isSell ? 'SHORT' : 'EXIT');

                        figures.push({{ 
                            type: 'circle', 
                            attrs: {{ x: coord.x, y: coord.y, r: 8 }}, 
                            styles: {{ style: 'fill', color: color }} 
                        }});

                        figures.push({{
                            type: 'text',
                            attrs: {{ x: coord.x, y: isBuy ? coord.y + 25 : coord.y - 25, text: label, align: 'center' }},
                            styles: {{ color: color, size: 14, weight: '900' }}
                        }});
                    }}
                    return figures;
                }}
            }});

            const points = SOVEREIGN_TRADE_EVENTS.map(t => ({{ timestamp: t.timestamp, value: t.price }}));
            chart.createOverlay({{
                name: 'sovereignDecisions',
                id: 'sovereign_trades_main',
                points: points,
                extendData: SOVEREIGN_TRADE_EVENTS,
                visible: true,
                zLevel: 1000
            }});
        }};
    """

    # 6. دمج البيانات في القالب
    html_standalone = html_template.replace("<script>", f"<script>\n{standalone_datafeed}\n")
    html_standalone = html_standalone.replace(
        "Sovereign Canvas Pro | كانفاس السيادة المحترف",
        f"🦁 FLASHBACK REPORT | {symbol} | {datetime.now().strftime('%Y-%m-%d')}"
    )

    # 7. تعطيل الوظائف الأصلية التي تحاول الاتصال بـ API
    html_standalone = html_standalone.replace("async function injectSovereignWaves()", "async function _disabled_injectSovereignWaves()")
    html_standalone = html_standalone.replace("async function injectSovereignDecisions()", "async function _disabled_injectSovereignDecisions()")
    
    # تحويل التعديلات المتأخرة إلى فورية
    html_standalone = html_standalone.replace("// Inject waves after a short delay", "injectSovereignWaves(); injectSovereignDecisions();")

    # 8. حفظ الملف النهائي
    reports_dir = os.path.join(project_root, "reports", "flashback")
    os.makedirs(reports_dir, exist_ok=True)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_path = os.path.join(reports_dir, f"event_transparency_canvas_{ts}.html")

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_standalone)

    logger.info(f"✅ Standalone Canvas Ready: {output_path}")


# ==============================================================================
# ENTRY POINT
# ==============================================================================
if __name__ == "__main__":
    asyncio.run(generate_event_transparency_report())
