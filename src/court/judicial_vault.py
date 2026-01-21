import aiosqlite
import json
import logging
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

logger = logging.getLogger("ArenaFlows.Court.JudicialVault")

class JudicialVault(BaseAgent):
    """
    خزينة السجلات القضائية (Judicial Vault).
    المسؤول عن الأرشفة الدائمة للسوابق والنتائج والتعلم التاريخي.
    نسخة محسنة تعمل بشكل غير متزامن (Async) لضمان عدم توقف النظام.
    """
    def __init__(self, name: str, bus: MessageBus, db_path: str = "data/court/judicial_memory.db"):
        super().__init__(name, bus)
        self.db_path = db_path
        # لا نقوم بتهيئة قاعدة البيانات هنا لتجنب العمليات الثقيلة في الـ constructor

    async def setup(self):
        """تهيئة الاتصال والاشتراك في الأحداث."""
        await self._init_db()
        self.logger.info(f"🏛️ خزينة السجلات القضائية (Async) جاهزة في: {self.db_path}")
        
        # الاشتراك في نتائج التقييم من محرك الثقة
        self.subscribe("trust.case_evaluated", self.on_case_evaluated)

    async def _init_db(self):
        """تهيئة جداول قاعدة البيانات بشكل غير متزامن."""
        import os
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        async with aiosqlite.connect(self.db_path, timeout=30.0) as db:
            # تفعيل وضع WAL لزيادة كفاءة التزامن ومنع الـ Lock
            await db.execute("PRAGMA journal_mode=WAL")
            await db.execute("PRAGMA synchronous=NORMAL")
            
            await db.execute("""
                CREATE TABLE IF NOT EXISTS cases (
                    case_id TEXT PRIMARY KEY,
                    symbol TEXT,
                    timestamp DATETIME,
                    verdict_action TEXT,
                    verdict_score REAL,
                    entry_price REAL,
                    final_price REAL,
                    outcome_trend TEXT,
                    is_correct INTEGER,
                    hunter TEXT,
                    motive TEXT,
                    full_payload TEXT
                )
            """)
            # تأمين التوافق مع النسخ القديمة عبر إضافة الأعمدة إن لم توجد
            try:
                await db.execute("ALTER TABLE cases ADD COLUMN hunter TEXT")
            except: pass
            try:
                await db.execute("ALTER TABLE cases ADD COLUMN motive TEXT")
                self.logger.info("✅ تم ترقية سجلات المحكمة بنجاح لاستيعاب الدوافع الهيكلية.")
            except: pass

            await db.execute("""
                CREATE TABLE IF NOT EXISTS testimonies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id TEXT,
                    judge_name TEXT,
                    action TEXT,
                    confidence REAL,
                    is_aligned INTEGER,
                    FOREIGN KEY (case_id) REFERENCES cases(case_id)
                )
            """)
            await db.commit()

    async def on_case_evaluated(self, event: ArenaEvent):
        """أرشفة القضية بعد تقييم نتيجتها النهائية."""
        data = event.payload
        case_id = data.get("case_id")
        
        def json_serial(obj):
            if isinstance(obj, datetime):
                return obj.isoformat()
            raise TypeError ("Type %s not serializable" % type(obj))

        try:
            async with aiosqlite.connect(self.db_path, timeout=30.0) as db:
                ts = data.get("timestamp")
                if isinstance(ts, datetime):
                    ts = ts.isoformat()
                
                # حفظ البيانات الأساسية للقضية (بما في ذلك الصياد والدافع)
                await db.execute("""
                    INSERT OR REPLACE INTO cases (
                        case_id, symbol, timestamp, verdict_action, verdict_score, 
                        entry_price, final_price, outcome_trend, is_correct, 
                        hunter, motive, full_payload
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    case_id,
                    data.get("symbol", "BTCUSDT"),
                    ts,
                    data.get("verdict_action"),
                    data.get("verdict_score", 0.0),
                    data.get("entry_price"),
                    data.get("final_price"),
                    data.get("actual_trend"),
                    1 if data.get("verdict_action") == data.get("actual_trend") else 0,
                    data.get("hunter", "UNKNOWN"),
                    data.get("motive", "No motive provided"),
                    json.dumps(data, default=json_serial)
                ))
                
                # حذف الشهادات القديمة
                await db.execute("DELETE FROM testimonies WHERE case_id = ?", (case_id,))
                
                # حفظ الشهادات الفردية
                STABILITY_ACTIONS = ["HOLD", "NEUTRAL", "WAIT", "DORMANT", "WAITING"]
                judges_to_update = []
                
                actual_trend = data.get("actual_trend")
                is_actual_stable = actual_trend in STABILITY_ACTIONS

                for t in data.get("testimonies", []):
                    judge_name = t.get("judge_name")
                    judge_action = t.get("action")
                    
                    # منطق الانسجام السيادي (Sovereign Alignment)
                    # يعتبر منسجماً إذا تطابق الفعلان نصياً، أو إذا كان كلاهما يدلان على الاستقرار
                    is_aligned = 0
                    if judge_action == actual_trend:
                        is_aligned = 1
                    elif is_actual_stable and judge_action in STABILITY_ACTIONS:
                        is_aligned = 1

                    await db.execute("""
                        INSERT INTO testimonies (case_id, judge_name, action, confidence, is_aligned)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        case_id,
                        judge_name,
                        judge_action,
                        t.get("confidence"),
                        is_aligned
                    ))
                    
                    # حصر التحديث في القضاة الفنيين فقط (استبعاد الوكلاء الرقابيين والصيادين)
                    forbidden_agents = [
                        "SovereignBank", "Chronos", "EconomicSentinel", "SentinelX", 
                        "JudicialAuditor", "WhaleHunter", "WhaleHunterV2", "SonTrust", 
                        "TheSonTrustV2", "SovereignLight", "SovereignTitan", "RiseAndShine", "GoldenBeast"
                    ]
                    if judge_name not in forbidden_agents:
                        judges_to_update.append(judge_name)
                
                await db.commit()
                
                # بث تحديث الولاء للـ Canvas
                loyalty_stats = {}
                for j_name in set(judges_to_update):
                    stats = await self.get_judge_stats(j_name)
                    loyalty_stats[j_name] = stats
                
                await self.emit("court.loyalty_update", loyalty_stats)
                self.logger.info(f"📚 تم أرشفة القضية {case_id} وبث إحصائيات الولاء لـ {len(loyalty_stats)} قضاة.")
                
        except Exception as e:
            self.logger.error(f"❌ خطأ في أرشفة القضية {case_id}: {e}")

    async def get_recent_precedents(self, action: str, limit: int = 5) -> List[Dict]:
        """استرجاع السوابق القضائية الأخيرة لقرار معين."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute("""
                    SELECT is_correct, outcome_trend, timestamp 
                    FROM cases 
                    WHERE verdict_action = ? 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (action, limit)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            self.logger.error(f"❌ خطأ في استرجاع السوابق: {e}")
            return []

    async def get_judge_stats(self, judge_name: str) -> Dict:
        """تحليل أداء قاضٍ معين بناءً على التاريخ."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                async with db.execute("""
                    SELECT COUNT(*), SUM(is_aligned) 
                    FROM testimonies 
                    WHERE judge_name = ?
                """, (judge_name,)) as cursor:
                    result = await cursor.fetchone()
                    if not result or result[0] == 0:
                        return {"total_testimonies": 0, "correct_predictions": 0, "accuracy": 0}
                    
                    total, correct = result
                    # قد يعود SUM بـ None إذا لم توجد سجلات
                    correct = correct if correct is not None else 0
                    accuracy = (correct / total * 100) if total > 0 else 0
                    return {
                        "total_testimonies": total,
                        "correct_predictions": correct,
                        "accuracy": accuracy
                    }
        except Exception as e:
            self.logger.error(f"❌ خطأ في تحليل أداء القاضي {judge_name}: {e}")
            return {"total_testimonies": 0, "correct_predictions": 0, "accuracy": 0}

    async def get_judge_history(self, judge_name: str, limit: int = 50) -> List[Dict]:
        """استرجاع السجل التاريخي لقاضٍ معين."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute("""
                    SELECT t.*, c.timestamp as case_time, c.verdict_action, c.outcome_trend 
                    FROM testimonies t
                    JOIN cases c ON t.case_id = c.case_id
                    WHERE t.judge_name = ?
                    ORDER BY c.timestamp DESC
                    LIMIT ?
                """, (judge_name, limit)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            self.logger.error(f"❌ خطأ في استرجاع تاريخ القاضي {judge_name}: {e}")
            return []

    async def verify_truth(self, statement: str, market_data: Dict[str, Any]) -> float:
        """
        ⚖️ طبقة الصدق (Truth Layer)
        التحقق من مصداقية الادعاءات بمقارنتها بالواقع (Market Data).
        Returns:
            float: درجة الصدق (0.0 = كاذب, 1.0 = صادق).
        """
        truth_score = 0.5 # محايد افتراضياً
        
        try:
            current_price = market_data.get("close", 0)
            open_price = market_data.get("open", 0)
            
            # تحليل بسيط للادعاءات (Keywords)
            claim_bullish = any(x in statement.lower() for x in ["صعود", "شراء", "bullish", "buy", "up"])
            claim_bearish = any(x in statement.lower() for x in ["هبوط", "بيع", "bearish", "sell", "down"])
            
            market_bullish = current_price > open_price
            
            if claim_bullish:
                if market_bullish:
                    truth_score = 1.0 # مطابق للواقع
                else:
                    truth_score = 0.0 # كذب صريح (يدعي الصعود والسعر يهبط)
            
            elif claim_bearish:
                if not market_bullish:
                    truth_score = 1.0
                else:
                    truth_score = 0.0
            
            self.logger.info(f"⚖️ فحص الصدق: الادعاء='{statement}' | الواقع={'Bullish' if market_bullish else 'Bearish'} | النتيجة={truth_score}")
            return truth_score
            
        except Exception as e:
            self.logger.error(f"❌ خطأ في طبقة الصدق: {e}")
            return 0.5 # الشك يفسر لصالح المتهم (أو المحايدة)
