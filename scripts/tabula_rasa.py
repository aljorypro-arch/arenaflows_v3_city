import os
import shutil
import logging

# إعداد التنبيهات
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger("Sovereign.TabulaRasa")

def execute_tabula_rasa():
    """تنفيذ بروتوكول المسح الشامل للمنظومة السيادية (حذف فيزيائي كامل)."""
    
    # تحديد المجلد الجذري للمشروع
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # قائمة المجلدات المراد تطهير ملفاتها بالكامل
    CLEANUP_PATHS = [
        os.path.join(BASE_DIR, "logs"),
        os.path.join(BASE_DIR, "data", "court"),
        os.path.join(BASE_DIR, "data", "court_live")
    ]

    print("\n" + "="*50)
    print("🛡️  SOVEREIGN PROTOCOL: TABULA RASA (الحذف الفيزيائي)  🛡️")
    print("="*50 + "\n")

    for folder in CLEANUP_PATHS:
        if os.path.exists(folder):
            try:
                files_deleted = 0
                for filename in os.listdir(folder):
                    file_path = os.path.join(folder, filename)
                    try:
                        if os.path.isfile(file_path) or os.path.islink(file_path):
                            os.remove(file_path) # حذف فيزيائي للملف (بما في ذلك الحواسب)
                            files_deleted += 1
                        elif os.path.isdir(file_path):
                            shutil.rmtree(file_path) # حذف المجلدات الفرعية
                            files_deleted += 1
                    except Exception as e:
                        logger.error(f"❌ فشل حذف {file_path}: {e}")
                
                logger.info(f"✅ تم تطهير المجلد [{os.path.basename(folder)}] وحذف {files_deleted} ملف/مجلد.")
            except Exception as e:
                logger.error(f"❌ فشل الوصول للمجلد {folder}: {e}")
        else:
            logger.warning(f"⚠️ المجلد [{os.path.basename(folder)}] غير موجود.")

    print("\n" + "="*50)
    print("✨  تم الحذف الفيزيائي الشامل واستعادة النقاء  ✨")
    print("="*50 + "\n")

if __name__ == "__main__":
    execute_tabula_rasa()
