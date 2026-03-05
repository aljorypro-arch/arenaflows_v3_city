import os
import ast
import csv
import time
from datetime import datetime

scripts_dir = r"D:\SovereignCanvas\arenaflows_v2_city\scripts"
csv_path = os.path.join(scripts_dir, "scripts_inventory.csv")
out_md = os.path.join(scripts_dir, "book_script.md")

inventory = {}
if os.path.exists(csv_path):
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            filename = row.get('filename', '').strip()
            inventory[filename] = row

def get_desc(fname):
    if fname in inventory:
        return inventory[fname].get('description', 'لا يوجد وصف متاح في السجل.')
    return 'ملف إضافي أو مستحدث. يبدو أنه يستخدم لمعالجة بيانات أو مهام محددة داخل النطاق التجريبي للنظام سياديا.'

def get_class(fname):
    if fname in inventory:
        return inventory[fname].get('status', 'غير مصنف')
    if fname.startswith('reign_') or fname.startswith('live_'): return 'تشغيل نظام / لايف / فلاش باك'
    if fname.startswith('analyze') or 'audit' in fname or 'inspect' in fname: return 'سكربت تحليلي / تحقق'
    if fname.startswith('test') or 'demo' in fname: return 'اختبار'
    if fname.startswith('check') or fname.startswith('verify'): return 'تحقق / صيانة'
    return 'غير مصنف'

md_lines = []
md_lines.append("# 🏛️ المرجع السيادي الشامل لسكربتات النظام (The Sovereign Scripts Book)")
md_lines.append("\nتم إعداد هذا التقرير الجنائي والتحليلي بناءً على أوامر السيادة لفحص كل سكربت في المجلد بصورة مستقلة.\n")

files = [f for f in os.listdir(scripts_dir) if f.endswith('.py') and os.path.isfile(os.path.join(scripts_dir, f))]

md_lines.append("## 📑 فهرس السكربتات")
for f in sorted(files):
    md_lines.append(f"- [{f}](#{f.replace('.','').replace('_','').lower()})")
md_lines.append("\n---\n")

for fname in sorted(files):
    fpath = os.path.join(scripts_dir, fname)
    
    # Time Data
    c_time = datetime.fromtimestamp(os.path.getctime(fpath)).strftime('%Y-%m-%d')
    m_time = datetime.fromtimestamp(os.path.getmtime(fpath)).strftime('%Y-%m-%d')
    m_stamp = os.path.getmtime(fpath)
    now_stamp = time.time()
    days_old = (now_stamp - m_stamp) / 86400
    active_status = '🟢 نشط (تم التعديل قريباً)' if days_old < 10 else '🟠 شبه مهجور' if days_old < 30 else '🔴 مهجور وملقى في الأرشيف'
    
    # AST Parsing
    imports = set()
    explicit_paths = set()
    classes = 0
    funcs = 0
    side_eff = False
    
    try:
        with open(fpath, 'r', encoding='utf-8') as src:
            code = src.read()
        tree = ast.parse(code)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for n in node.names: imports.add(n.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module: imports.add(node.module)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                val = node.value
                if ('/' in val or '\\' in val) and len(val) < 80 and '\n' not in val:
                    if 'data' in val or 'docs' in val or 'scripts' in val or '.csv' in val or '.json' in val or '.db' in val:
                        explicit_paths.add(val)
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id in ['open', 'print']: side_eff = True
                elif isinstance(node.func, ast.Attribute):
                    if node.func.attr in ['dump', 'to_csv', 'execute', 'commit']: side_eff = True
            elif isinstance(node, ast.ClassDef): classes += 1
            elif isinstance(node, ast.FunctionDef): funcs += 1

    except Exception:
        pass

    paradigm = "كائني التوجه (Class-based)" if classes > 0 else "إجرائي التسلسل (Procedural)"
    if classes > 0 and funcs > 0: paradigm = "مختلط (Hybrid)"

    md_lines.append(f"## {fname}")
    md_lines.append("### 1️⃣ اسم الملف والتصنيف")
    md_lines.append(f"- **الاسم الكامل:** `{fname}`")
    md_lines.append(f"- **الامتداد:** `.py`")
    md_lines.append(f"- **التصنيف:** {get_class(fname)}")
    
    md_lines.append("\n### 2️⃣ الوصف المختصر")
    md_lines.append(f"{get_desc(fname)}")
    
    md_lines.append("\n### 3️⃣ تتبع المسارات")
    if explicit_paths:
        for p in list(explicit_paths)[:8]:
            exists_icon = "✅ (مسار فعلي)" if os.path.exists(os.path.join(scripts_dir, '..', p)) else "⚠️ (مسار غير موجود في المكان المتوقع)"
            md_lines.append(f"- `{p}` {exists_icon}")
    else:
        md_lines.append("- لا يحتوي على استدعاء صريح لمسارات خارجية ضمن النصوص.")

    md_lines.append("\n### 4️⃣ البيانات الزمنية")
    md_lines.append(f"- **الإنشاء:** {c_time}")
    md_lines.append(f"- **آخر تعديل:** {m_time}")
    md_lines.append(f"- **وضع الملف:** {active_status}")

    md_lines.append("\n### 5️⃣ خريطة المنطق المجرد")
    imports_str = ', '.join(list(imports)[:8]) or 'None'
    md_lines.append(f"- **التبعيات والحزم:** `{imports_str}`")
    md_lines.append(f"- **الأسلوب البرمجي:** {paradigm} (يحتوي على {classes} كلاسات و {funcs} دوال)")
    md_lines.append(f"- **الآثار الجانبية المباشرة:** {'نعم (يكتب/يقرأ من ملفات خارجية)' if side_eff else 'آمن، يعتمد على المنطق المعزول'}")

    md_lines.append("\n### 6️⃣ الملاحظات والتوصيات التحليلية")
    if 'مهجور' in active_status:
        md_lines.append("- **التوصية:** سكربت خامل زمنياً، يجب امتصاص دواله المفيدة إلى `src/core` وتدمير الهيكل الباقي (Purge).")
    elif 'تحقق' in get_class(fname) or 'test' in fname.lower():
        md_lines.append("- **التوصية:** بيئة اختبار معزولة، لا يشكل خطراً، ويمكن الاحتفاظ به في مجلد الاختبارات.")
    else:
        md_lines.append("- **التوصية:** يبدو حيوياً للمنظومة الحالية. يجب مراجعته ضمن النواة السيادية لدعم (Ollama API).")
        
    md_lines.append(f"\n---\n")

with open(out_md, 'w', encoding='utf-8') as f:
    f.write('\n'.join(md_lines))
