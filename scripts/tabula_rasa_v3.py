import os
import logging
import sys

# إعداد التنبيهات
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger("Sovereign.TabulaRasaV3")

def execute_tabula_rasa_v3():
    """تصفير نظام Sovereign V3 بالكامل (Logs, DB, Karma)."""
    
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # الملفات المستهدفة للتصفير
    TARGETS = [
        os.path.join(BASE_DIR, "logs", "reign_v3.log"),
        os.path.join(BASE_DIR, "data", "court_live", "sovereign_court.db"),
        os.path.join(BASE_DIR, "data", "karma_ledger.json")
    ]

    print("\n" + "="*60)
    print("🛡️  SOVEREIGN V3 PROTOCOL: TABULA RASA (تصفير النظام الثالث)  🛡️")
    print("="*60)
    print("⚠️  تحذير: سيتم حذف البيانات التالية نهائياً:")
    print("   1. سجلات الجلسات (Logs).")
    print("   2. أرشيف القضايا (Database).")
    print("   3. سمعة القضاة (Karma Weights) - سيعود الجميع لنقطة الصفر.")
    print("="*60 + "\n")

    confirm = input("هل أنت متأكد؟ اكتب 'CONFIRM' للمتابعة: ")
    if confirm != "CONFIRM":
        print("❌ تم إلغاء العملية.")
        return

    deleted_count = 0
    for file_path in TARGETS:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.info(f"✅ تم حذف: {os.path.basename(file_path)}")
                deleted_count += 1
            except Exception as e:
                logger.error(f"❌ فشل حذف {file_path}: {e}")
        else:
            logger.warning(f"⚠️ الملف غير موجود أصلاً: {os.path.basename(file_path)}")

    print("\n✨ تم تصفير النظام بنجاح. العهد الجديد يبدأ الآن.")

if __name__ == "__main__":
    execute_tabula_rasa_v3()
