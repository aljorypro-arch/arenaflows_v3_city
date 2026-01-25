"""
🏭 مصنع استراتيجيات ArenaScript (The Factory)
يقوم بقراءة ملفات .arena وتحويلها إلى كود بايثون Python Agents.

الاستخدام:
  python scripts/compile_strats.py
"""
import os
import sys

# إضافة المسار الجذري
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.compiler.transpiler import ArenascriptTranspiler
from src.compiler.validator import ArenaScriptValidator

# المسارات
# المسارات
SOURCE_DIR = "src/strategies/codeArena"  # أين تضع ملفات .arena
OUTPUT_DIR = "src/strategies"            # أين تخرج ملفات .py

def main():
    print("🏭 بدء مصنع ArenaScript...")
    
    transpiler = ArenascriptTranspiler()
    validator = ArenaScriptValidator()
    
    # التأكد من وجود المجلدات
    os.makedirs(SOURCE_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # البحث عن ملفات .arena
    files = [f for f in os.listdir(SOURCE_DIR) if f.endswith(".arena")]
    
    if not files:
        print(f"⚠️ لم يتم العثور على ملفات .arena في {SOURCE_DIR}")
        print("💡 قم بإنشاء ملف استراتيجية جديد، مثال: src/strategies/MyBeast.arena")
        return

    for filename in files:
        try:
            print(f"🔍 فحص {filename} ...")
            strategy_name = filename.replace(".arena", "")
            filepath = os.path.join(SOURCE_DIR, filename)
            
            with open(filepath, "r", encoding="utf-8") as f:
                code = f.read()
            
            # 1. التدقيق (Validation)
            is_valid, errors = validator.validate(code)
            
            if not is_valid:
                print(f"❌ خطأ في {filename}:")
                for err in errors:
                    print(f"   - {err}")
                continue # تخطي هذا الملف
            
            if validator.warnings:
                for warn in validator.warnings:
                    print(f"   ⚠️ تنبيه: {warn}")

            # 2. التحويل (Transpilation)
            python_code = transpiler.transpile(strategy_name, code)
            
            # الحفظ
            # الحفظ
            # نستخدم نفس الاسم الأصلي للملف للحفاظ على التوافق إذا أمكن، أو strategy_name
            # لكن المعيار هو strategy_lowercase.py في المجلد الجديد
            output_filename = filename.replace(".arena", ".py") 
            # output_path = os.path.join(OUTPUT_DIR, f"strategy_{strategy_name.lower()}.py")
            output_path = os.path.join(OUTPUT_DIR, output_filename)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(python_code)
                
            print(f"✅ تم تصنيع: {strategy_name} -> {output_path}")
            
        except Exception as e:
            print(f"❌ فشل تصنيع {filename}: {e}")

    print("🏁 انتهى التصنيع.")

if __name__ == "__main__":
    main()
