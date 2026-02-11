import sqlite3

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_flashback\flashback_v5.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# الحصول على قائمة الجداول
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("📊 Tables in flashback_v5.db:")
for table in tables:
    print(f"   • {table[0]}")
    
    # الحصول على بنية الجدول
    cursor.execute(f"PRAGMA table_info({table[0]})")
    columns = cursor.fetchall()
    
    print(f"     Columns:")
    for col in columns:
        print(f"        - {col[1]} ({col[2]})")
    
    # عرض عدد الصفوف
    cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
    count = cursor.fetchone()[0]
    print(f"     Rows: {count}\n")

conn.close()
