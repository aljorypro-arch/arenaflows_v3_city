import sqlite3
import json
import logging
from datetime import datetime

logger = logging.getLogger("ArenaFlows.Court.DB")

class JudicialRecorderDB:
    """
    🗄️ أرشيف المحكمة (Database).
    يسجل وقائع الجلسات والأحكام في قاعدة بيانات SQLite.
    """
    def __init__(self, db_path=r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """إنشاء الجداول إذا لم تكن موجودة."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # جدول الجلسات (القضايا)
        c.execute('''CREATE TABLE IF NOT EXISTS sessions (
                        id TEXT PRIMARY KEY,
                        timestamp TEXT,
                        symbol TEXT,
                        final_action TEXT,
                        final_score REAL,
                        consensus_details TEXT,
                        trigger_type TEXT,
                        trigger_data TEXT,
                        time_since_event REAL
                    )''')
        
        # جدول الأصوات (الشهادات)
        c.execute('''CREATE TABLE IF NOT EXISTS votes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT,
                        judge_name TEXT,
                        direction TEXT,
                        confidence REAL,
                        reason TEXT,
                        verdict_id TEXT,
                        timestamp TEXT,
                        signature TEXT,
                        entry_price REAL,
                        stop_loss REAL,
                        take_profit REAL,
                        FOREIGN KEY(session_id) REFERENCES sessions(id)
                    )''')
        
        conn.commit()
        conn.close()

    def record_session(self, session_id: str, symbol: str, verdict: dict, votes: list, forced_timestamp: str = None, trigger_reason: dict = None):
        """تسجيل جلسة كاملة."""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # استخدام التوقيت القسري (بينانس UTC) إذا وجد، وإلا استخدام التوقيت المحلي
            record_time = forced_timestamp if forced_timestamp else datetime.now().isoformat()

            # استخراج بيانات trigger  
            trigger_type = None
            trigger_data_json = None
            time_since_event = None
            
            if trigger_reason:
                trigger_type = trigger_reason.get('primary_event_type')
                time_since_event = trigger_reason.get('time_since_first_event')
                # تحويل كامل البيانات إلى JSON
                trigger_data_json = json.dumps(trigger_reason)

            # 1. تسجيل الجلسة (الحكم النهائي)
            # استخدام INSERT OR IGNORE لمنع تكرار نفس رقم القضية (الذي يعتمد على الدقيقة)
            try:
                c.execute('''INSERT OR IGNORE INTO sessions 
                             (id, timestamp, symbol, final_action, final_score, consensus_details,
                              trigger_type, trigger_data, time_since_event)
                             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
                             (session_id, record_time, symbol, 
                              verdict['action'], verdict['score'], verdict['details'],
                              trigger_type, trigger_data_json, time_since_event))
            except sqlite3.OperationalError as e:
                # Fallback إذا لم تكن الأعمدة الجديدة موجودة بعد (قبل Migration)
                if "no such column" in str(e).lower():
                    logger.warning(f"⚠️ Database not migrated yet, using legacy schema")
                    c.execute('''INSERT OR IGNORE INTO sessions (id, timestamp, symbol, final_action, final_score, consensus_details)
                                 VALUES (?, ?, ?, ?, ?, ?)''', 
                                 (session_id, record_time, symbol, 
                                  verdict['action'], verdict['score'], verdict['details']))
                else:
                    raise
            
            # 2. تسجيل أصوات القضاة
            for v in votes:
                c.execute('''INSERT INTO votes (session_id, judge_name, direction, confidence, reason, 
                                                 verdict_id, timestamp, signature, entry_price, stop_loss, take_profit)
                             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                             (session_id, v.judge_name, v.direction, v.confidence, v.comment,
                              v.verdict_id, v.timestamp, v.signature, v.entry_price, v.stop_loss, v.take_profit))
                
            conn.commit()
            conn.close()
            
            if trigger_type:
                logger.info(f"🗄️ تم أرشفة القضية {session_id} [Trigger: {trigger_type}] في قاعدة البيانات.")
            else:
                logger.info(f"🗄️ تم أرشفة القضية {session_id} في قاعدة البيانات.")
            
        except Exception as e:
            logger.error(f"❌ فشل أرشفة القضية في قاعدة البيانات: {e}")

import os
