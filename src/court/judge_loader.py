import importlib
import inspect
import os
import sys
import logging
from typing import List, Any
from src.core.agent import BaseAgent

logger = logging.getLogger("ArenaFlows.Court.Loader")

class JudgeLoader:
    """
    🧩 محمل القضاة الديناميكي (Plug-and-Play Judge Loader).
    يقوم بمسح المجلدات وتحميل أي استراتيجية مؤهلة لتكون قاضياً (Implements 'get_verdict').
    """
    
    @staticmethod
    def load_judges_from_folder(folder_path: str, bus: Any) -> List[Any]:
        judges = []
        
        # التأكد من المسار
        abs_path = os.path.abspath(folder_path)
        if not os.path.exists(abs_path):
            logger.error(f"❌ المجلد غير موجود: {abs_path}")
            return []

        logger.info(f"🔎 جاري مسح المجلد بحثاً عن قضاة: {abs_path}")
        
        # إضافة المسار للنظام لاستيراد الوحدات
        if abs_path not in sys.path:
            sys.path.append(abs_path)

        # اكتشاف جذر المشروع بناءً على موقع هذا الملف (src/court/judge_loader.py)
        current_file_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(os.path.join(current_file_dir, "..", ".."))
        
        rel_folder = os.path.relpath(abs_path, project_root)
        module_prefix = rel_folder.replace(os.sep, ".")
        
        for filename in os.listdir(abs_path):
            if filename.endswith(".py") and not filename.startswith("__"):
                module_name = filename[:-3]
                full_module_path = f"{module_prefix}.{module_name}"
                
                try:
                    # محاولة الاستيراد الديناميكي
                    module = importlib.import_module(full_module_path)
                    
                    # البحث عن الكلاسات داخل الملف
                    for name, obj in inspect.getmembers(module, inspect.isclass):
                        # الشرط 0: الكلاس معرف داخل الموديل نفسه (وليس مستورداً)
                        if obj.__module__ != full_module_path:
                            continue

                        # الشرط 1: يرث من BaseAgent (ليكون لديه القدرة على الاتصال بالسوق)
                        if issubclass(obj, BaseAgent) and obj is not BaseAgent:
                            # الشرط 2: لديه دالة get_verdict (مؤهل ليكون قاضياً)
                            if hasattr(obj, 'get_verdict') and inspect.iscoroutinefunction(obj.get_verdict):
                                
                                # تم العثور على قاضٍ! لنقم بتعيينه
                                judge_instance = obj(name, bus)
                                judges.append(judge_instance)
                                logger.info(f"✅ تم تجنيد القاضي: {name} من {filename}")
                            else:
                                # استراتيجية قديمة لا تصلح للمجلس V3
                                logger.debug(f"⚠️ تجاهل {name}: لا يملك get_verdict")

                except Exception as e:
                    logger.warning(f"⚠️ فشل تحميل الملف {filename}: {e}")

        logger.info(f"🎉 تم تحميل {len(judges)} قاضٍ بنجاح.")
        return judges
