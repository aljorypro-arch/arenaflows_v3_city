"""
سكريبت لتحديث قاعدة بيانات sovereign_court.db
إضافة الأعمدة الجديدة لجدول votes
"""

import sqlite3
import os

DB_PATH = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def update_database():
    """تحديث قاعدة البيانات بإضافة الأعمدة الجديدة."""
    
    if not os.path.exists(DB_PATH):
        print(f"❌ قاعدة البيانات غير موجودة: {DB_PATH}")
        return
    
    print(f"📂 فتح قاعدة البيانات: {DB_PATH}")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # التحقق من الأعمدة الموجودة
        cursor.execute("PRAGMA table_info(votes)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"✅ الأعمدة الحالية: {columns}")
        
        # قائمة الأعمدة الجديدة
        new_columns = {
            'verdict_id': 'TEXT',
            'timestamp': 'TEXT',
            'signature': 'TEXT',
            'entry_price': 'REAL',
            'stop_loss': 'REAL',
            'take_profit': 'REAL'
        }
        
        # إضافة الأعمدة المفقودة
        for col_name, col_type in new_columns.items():
            if col_name not in columns:
                try:
                    cursor.execute(f"ALTER TABLE votes ADD COLUMN {col_name} {col_type}")
                    print(f"✅ تم إضافة العمود: {col_name}")
                except Exception as e:
                    print(f"⚠️ خطأ في إضافة {col_name}: {e}")
            else:
                print(f"⏭️ العمود موجود مسبقاً: {col_name}")
        
        conn.commit()
        
        # التحقق النهائي
        cursor.execute("PRAGMA table_info(votes)")
        final_columns = [row[1] for row in cursor.fetchall()]
        print(f"\n✅ الأعمدة بعد التحديث: {final_columns}")
        
        conn.close()
        print("\n✅ تم تحديث قاعدة البيانات بنجاح!")
        
    except Exception as e:
        print(f"❌ خطأ: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("🔧 تحديث قاعدة بيانات sovereign_court.db")
    print("=" * 60)
    
    # تحذير
    print("\n⚠️ تأكد من إيقاف النظام قبل التحديث!")
    choice = input("هل تريد المتابعة؟ (y/n): ")
    
    if choice.lower() == 'y':
        update_database()
    else:
        print("❌ تم الإلغاء")
