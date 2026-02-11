"""
💾 Migration Script: Event-Driven Court System
================================================

هذا السكريبت يرقي قاعدة بيانات المحكمة السيادية لدعم Event-Driven + Time-Gated System.

التعديلات:
1. إضافة 3 أعمدة جديدة لجدول sessions
2. إنشاء جدول court_events لتتبع الأحداث البنيوية
3. إنشاء جدول session_metrics لقياس الأداء
4. إنشاء فهارس للأداء

الاستخدام:
    python scripts/migrate_db_for_event_system.py
"""

import sqlite3
import os
import logging
import shutil
from datetime import datetime
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("ArenaFlows.Migration")

def create_backup(db_path: str) -> str:
    """
    إنشاء نسخة احتياطية من قاعدة البيانات.
    
    Args:
        db_path: مسار قاعدة البيانات
        
    Returns:
        مسار النسخة الاحتياطية
    """
    if not os.path.exists(db_path):
        logger.warning(f"⚠️ قاعدة البيانات غير موجودة: {db_path}")
        return None
        
    backup_dir = os.path.join(os.path.dirname(db_path), "backups")
    os.makedirs(backup_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_filename = f"{Path(db_path).stem}_backup_{timestamp}.db"
    backup_path = os.path.join(backup_dir, backup_filename)
    
    logger.info(f"📦 Creating backup: {backup_path}")
    shutil.copy2(db_path, backup_path)
    logger.info(f"✅ Backup created successfully")
    
    return backup_path

def migrate_database(db_path: str, dry_run: bool = False) -> bool:
    """
    ترقية قاعدة البيانات لدعم Event-Driven System.
    
    Args:
        db_path: مسار قاعدة البيانات
        dry_run: إذا كان True، يعرض التعديلات فقط دون تطبيقها
        
    Returns:
        True إذا نجحت الترقية
    """
    if not os.path.exists(db_path):
        logger.warning(f"⏭️ Skipping non-existent database: {db_path}")
        return False
    
    logger.info(f"\n{'='*60}")
    logger.info(f"🗄️ Migrating database: {db_path}")
    logger.info(f"{'='*60}\n")
    
    if not dry_run:
        # إنشاء نسخة احتياطية
        backup_path = create_backup(db_path)
        if backup_path:
            logger.info(f"💾 Backup saved at: {backup_path}\n")
    
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        
        # ========================================
        # 1. تعديل جدول sessions
        # ========================================
        logger.info("📝 Step 1: Modifying sessions table")
        
        # التحقق من وجود الجدول
        c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sessions'")
        if not c.fetchone():
            logger.warning("⚠️ sessions table does not exist, creating it...")
            # إنشاء الجدول إذا لم يكن موجوداً
            c.execute('''CREATE TABLE IF NOT EXISTS sessions (
                            id TEXT PRIMARY KEY,
                            timestamp TEXT,
                            symbol TEXT,
                            final_action TEXT,
                            final_score REAL,
                            consensus_details TEXT
                        )''')
            logger.info("✅ Created sessions table")
        
        # إضافة الأعمدة الجديدة
        new_columns = [
            ("trigger_type", "TEXT"),
            ("trigger_data", "TEXT"),
            ("time_since_event", "REAL")
        ]
        
        for col_name, col_type in new_columns:
            try:
                if dry_run:
                    logger.info(f"   [DRY RUN] Would add column: {col_name} {col_type}")
                else:
                    c.execute(f"ALTER TABLE sessions ADD COLUMN {col_name} {col_type}")
                    logger.info(f"   ✅ Added column: {col_name}")
            except sqlite3.OperationalError as e:
                if "duplicate column name" in str(e).lower():
                    logger.info(f"   ⏭️ Column already exists: {col_name}")
                else:
                    raise
        
        # ========================================
        # 2. إنشاء جدول court_events
        # ========================================
        logger.info("\n📝 Step 2: Creating court_events table")
        
        if dry_run:
            logger.info("   [DRY RUN] Would create court_events table")
        else:
            c.execute('''
                CREATE TABLE IF NOT EXISTS court_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    symbol TEXT,
                    timestamp TEXT,
                    price REAL,
                    metadata TEXT,
                    was_processed INTEGER DEFAULT 0,
                    session_id TEXT,
                    FOREIGN KEY(session_id) REFERENCES sessions(id)
                )
            ''')
            logger.info("   ✅ Created court_events table")
        
        # ========================================
        # 3. إنشاء جدول session_metrics
        # ========================================
        logger.info("\n📝 Step 3: Creating session_metrics table")
        
        if dry_run:
            logger.info("   [DRY RUN] Would create session_metrics table")
        else:
            c.execute('''
                CREATE TABLE IF NOT EXISTS session_metrics (
                    session_id TEXT PRIMARY KEY,
                    total_events_pending INTEGER,
                    time_since_last_session REAL,
                    judges_voted INTEGER,
                    cpu_time_ms REAL,
                    FOREIGN KEY(session_id) REFERENCES sessions(id)
                )
            ''')
            logger.info("   ✅ Created session_metrics table")
        
        # ========================================
        # 4. إنشاء فهارس للأداء
        # ========================================
        logger.info("\n📝 Step 4: Creating performance indexes")
        
        indexes = [
            ("idx_events_timestamp", "court_events(timestamp)"),
            ("idx_events_symbol", "court_events(symbol)"),
            ("idx_events_processed", "court_events(was_processed)"),
            ("idx_events_type", "court_events(event_type)"),
            ("idx_sessions_timestamp", "sessions(timestamp)"),
            ("idx_sessions_trigger", "sessions(trigger_type)")
        ]
        
        for idx_name, idx_column in indexes:
            try:
                if dry_run:
                    logger.info(f"   [DRY RUN] Would create index: {idx_name} on {idx_column}")
                else:
                    c.execute(f"CREATE INDEX IF NOT EXISTS {idx_name} ON {idx_column}")
                    logger.info(f"   ✅ Created index: {idx_name}")
            except sqlite3.OperationalError as e:
                logger.warning(f"   ⚠️ Index issue for {idx_name}: {e}")
        
        # ========================================
        # 5. التحقق من السلامة
        # ========================================
        logger.info("\n📝 Step 5: Verification")
        
        # التحقق من الأعمدة الجديدة
        c.execute("PRAGMA table_info(sessions)")
        columns = [row[1] for row in c.fetchall()]
        
        expected_new_cols = ["trigger_type", "trigger_data", "time_since_event"]
        for col in expected_new_cols:
            if col in columns:
                logger.info(f"   ✅ Verified column exists: {col}")
            else:
                logger.error(f"   ❌ Column missing: {col}")
                return False
        
        # التحقق من الجداول الجديدة
        c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('court_events', 'session_metrics')")
        tables = [row[0] for row in c.fetchall()]
        
        if 'court_events' in tables:
            logger.info("   ✅ Verified table exists: court_events")
        else:
            logger.error("   ❌ Table missing: court_events")
            return False
            
        if 'session_metrics' in tables:
            logger.info("   ✅ Verified table exists: session_metrics")
        else:
            logger.error("   ❌ Table missing: session_metrics")
            return False
        
        # ========================================
        # 6. Commit التغييرات
        # ========================================
        if not dry_run:
            conn.commit()
            logger.info("\n💾 Changes committed successfully")
        else:
            logger.info("\n[DRY RUN] No changes were made")
        
        conn.close()
        
        logger.info(f"\n{'='*60}")
        logger.info(f"🎉 Migration completed successfully!")
        logger.info(f"{'='*60}\n")
        
        return True
        
    except Exception as e:
        logger.error(f"\n❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """نقطة الدخول الرئيسية."""
    
    logger.info("""
╔════════════════════════════════════════════════════════════╗
║   💾 ArenaFlows Event-Driven Court Migration Script       ║
║   Version: 1.0                                            ║
║   Purpose: Upgrade database schema for Event System       ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    # قائمة قواعد البيانات للترقية
    databases_to_migrate = []
    
    # 1. قاعدة البيانات الحية
    live_db = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"
    databases_to_migrate.append(("Live Database", live_db))
    
    # 2. قواعد بيانات Flashback
    flashback_dir = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_flashback"
    if os.path.exists(flashback_dir):
        for file in os.listdir(flashback_dir):
            if file.endswith(".db"):
                db_path = os.path.join(flashback_dir, file)
                databases_to_migrate.append((f"Flashback: {file}", db_path))
    
    # عرض قائمة قواعد البيانات
    logger.info(f"\n📋 Found {len(databases_to_migrate)} databases to migrate:\n")
    for name, path in databases_to_migrate:
        exists = "✅" if os.path.exists(path) else "❌"
        logger.info(f"   {exists} {name}")
        logger.info(f"      {path}\n")
    
    # السؤال عن التأكيد
    logger.info("\n⚠️  WARNING: This will modify your databases!")
    logger.info("   A backup will be created before any changes.\n")
    
    # تنفيذ الترقية
    success_count = 0
    failed_count = 0
    
    for name, db_path in databases_to_migrate:
        logger.info(f"\n\n{'#'*60}")
        logger.info(f"# Processing: {name}")
        logger.info(f"{'#'*60}")
        
        if migrate_database(db_path, dry_run=False):
            success_count += 1
        else:
            failed_count += 1
    
    # تقرير نهائي
    logger.info(f"\n\n{'='*60}")
    logger.info(f"📊 MIGRATION SUMMARY")
    logger.info(f"{'='*60}")
    logger.info(f"   ✅ Successful: {success_count}")
    logger.info(f"   ❌ Failed: {failed_count}")
    logger.info(f"   📦 Total: {len(databases_to_migrate)}")
    logger.info(f"{'='*60}\n")
    
    if failed_count == 0:
        logger.info("🎉 All databases migrated successfully!")
    else:
        logger.warning(f"⚠️  {failed_count} database(s) failed to migrate. Check logs above.")

if __name__ == "__main__":
    main()
