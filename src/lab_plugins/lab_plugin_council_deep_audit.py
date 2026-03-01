import os
import sqlite3
from typing import Dict

def run_forensic(context: dict) -> dict:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    
    db_path = context.get('db_path', r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\council_court.db")
    
    def verify_database_existence(db_path):
        if not os.path.exists(db_path):
            print(f"❌ Council Database not found: {db_path}")
            return False
        return True
    
    def establish_connection(db_path):
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            return conn, cursor
        except Exception as e:
            print(f"❌ Failed to connect to database: {e}")
            return None, None
    
    def print_audit_start_message():
        print("🏛️ Deep Audit: Starting...")
    
    def count_total_records(cursor):
        cursor.execute("SELECT COUNT(*) FROM votes")
        total = cursor.fetchone()[0]
        print(f"📊 Total Records in 'votes': {total}")
        return total
    
    def check_null_values(cursor, columns, total):
        for col in columns:
            cursor.execute(f"SELECT COUNT(*) FROM votes WHERE {col} IS NULL")
            null_count = cursor.fetchone()[0]
            pct = (null_count / total) * 100 if total > 0 else 0
            print(f"❌ {col} is NULL in: {null_count} rows ({pct:.1f}%)")
    
    def identify_ghost_records(cursor):
        cursor.execute("SELECT COUNT(*) FROM votes WHERE timestamp IS NULL AND session_id IS NULL")
        ghost_records = cursor.fetchone()[0]
        print(f"👻 Ghost Records (No Timestamp/Session): {ghost_records}")
    
    def determine_valid_data_range(cursor, total):
        cursor.execute("SELECT MIN(id), MAX(id) FROM votes WHERE timestamp IS NOT NULL")
        valid_range = cursor.fetchone()
        print(f"✅ Valid Data Range (ID): {valid_range}")
    
    if not verify_database_existence(db_path):
        return {}
    
    conn, cursor = establish_connection(db_path)
    if not conn or not cursor:
        return {}
    
    print_audit_start_message()
    
    total_records = count_total_records(cursor)
    columns = ["verdict_id", "timestamp", "entry_price", "signature"]
    check_null_values(cursor, columns, total_records)
    identify_ghost_records(cursor)
    determine_valid_data_range(cursor, total_records)
    
    conn.close()
    return {}