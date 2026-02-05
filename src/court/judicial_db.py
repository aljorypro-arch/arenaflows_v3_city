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
                        consensus_details TEXT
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

    def record_session(self, session_id: str, symbol: str, verdict: dict, votes: list):
        """تسجيل جلسة كاملة."""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # 1. تسجيل الجلسة (الحكم النهائي)
            # استخدام INSERT OR IGNORE لمنع تكرار نفس رقم القضية (الذي يعتمد على الدقيقة)
            c.execute('''INSERT OR IGNORE INTO sessions (id, timestamp, symbol, final_action, final_score, consensus_details)
                         VALUES (?, ?, ?, ?, ?, ?)''', 
                         (session_id, datetime.now().isoformat(), symbol, 
                          verdict['action'], verdict['score'], verdict['details']))
            
            # 2. تسجيل أصوات القضاة
            for v in votes:
                c.execute('''INSERT INTO votes (session_id, judge_name, direction, confidence, reason, 
                                                 verdict_id, timestamp, signature, entry_price, stop_loss, take_profit)
                             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                             (session_id, v.judge_name, v.direction, v.confidence, v.comment,
                              v.verdict_id, v.timestamp, v.signature, v.entry_price, v.stop_loss, v.take_profit))
                
            conn.commit()
            conn.close()
            logger.info(f"🗄️ تم أرشفة القضية {session_id} في قاعدة البيانات.")
            
        except Exception as e:
            logger.error(f"❌ فشل أرشفة القضية في قاعدة البيانات: {e}")

import os
