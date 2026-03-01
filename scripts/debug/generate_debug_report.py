import os
import re
import pandas as pd
from datetime import datetime

# المسارات
DEBUG_DIR = r"D:\SovereignCanvas\arenaflows_v2_city\scripts\debug"
OUTPUT_HTML = os.path.join(DEBUG_DIR, "debug_analysis_report.html")
OUTPUT_CSV = os.path.join(DEBUG_DIR, "debug_analysis_data.csv")

def analyze_file(file_path):
    """تحليل محتوى الملف وتقدير الفائدة"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # معايير التحليل
    use_sqlite = "sqlite3" in content.lower()
    use_pandas = "pandas" in content.lower() or "pd." in content.lower()
    has_audit = "audit" in content.lower() or "inspect" in content.lower()
    has_logic = "if " in content or "for " in content
    
    # تقدير الفائدة
    benefit_score = 0
    if use_sqlite: benefit_score += 40
    if use_pandas: benefit_score += 20
    if has_audit: benefit_score += 20
    if has_logic: benefit_score += 20
    
    # استخراج وصف مبدئي (أول سطر تعليق)
    description = "أداة تصحيح وتحليل"
    match = re.search(r'#.*', content)
    if match:
        description = match.group(0).replace('#', '').strip()
    
    return {
        "filename": os.path.basename(file_path),
        "description": description,
        "benefit_percentage": f"{benefit_score}%",
        "can_be_plugin": "نعم" if benefit_score >= 50 else "ربما",
        "tech_stack": f"{'sqlite3 ' if use_sqlite else ''}{'pandas ' if use_pandas else ''}".strip() or "Standard Python"
    }

def generate_reports():
    files = [f for f in os.listdir(DEBUG_DIR) if f.endswith('.py')]
    results = []
    
    for filename in files:
        if filename == "generate_debug_report.py": continue
        file_path = os.path.join(DEBUG_DIR, filename)
        results.append(analyze_file(file_path))
    
    # 1. إنشاء ملف CSV (Excel Compatible)
    df = pd.DataFrame(results)
    df.to_csv(OUTPUT_CSV, index=False, encoding='utf-8-sig')
    
    # 2. إنشاء ملف HTML
    html_content = f"""
    <div dir="rtl" style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #0f172a; color: #e2e8f0; padding: 30px; border-radius: 15px;">
        <h1 style="color: #38bdf8; text-align: center; border-bottom: 2px solid #38bdf8; padding-bottom: 10px;">🛡️ تقرير تحليل ملفات التصحيح (Debug) السيادي</h1>
        <p style="text-align: center; color: #94a3b8;">تاريخ التقرير: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <table style="width: 100%; border-collapse: collapse; margin-top: 25px; background: #1e293b; border-radius: 10px; overflow: hidden;">
            <thead>
                <tr style="background-color: #334155; color: #38bdf8;">
                    <th style="padding: 15px; border: 1px solid #475569;">اسم الملف</th>
                    <th style="padding: 15px; border: 1px solid #475569;">الوصف الوظيفي</th>
                    <th style="padding: 15px; border: 1px solid #475569;">التقنيات المستخدمة</th>
                    <th style="padding: 15px; border: 1px solid #475569;">فائدة التحويل لـ Plugin</th>
                    <th style="padding: 15px; border: 1px solid #475569;">قابلية التحويل</th>
                </tr>
            </thead>
            <tbody>
    """
    
    for r in results:
        status_color = "#10b981" if int(r['benefit_percentage'].replace('%','')) >= 50 else "#f59e0b"
        html_content += f"""
                <tr style="border-bottom: 1px solid #475569; transition: background 0.3s; cursor: default;">
                    <td style="padding: 15px; border: 1px solid #475569; font-weight: bold; color: #60a5fa;">{r['filename']}</td>
                    <td style="padding: 15px; border: 1px solid #475569;">{r['description']}</td>
                    <td style="padding: 15px; border: 1px solid #475569;"><code style="background: #0f172a; padding: 4px 8px; border-radius: 5px;">{r['tech_stack']}</code></td>
                    <td style="padding: 15px; border: 1px solid #475569; text-align: center; font-weight: bold; color: {status_color};">{r['benefit_percentage']}</td>
                    <td style="padding: 15px; border: 1px solid #475569; text-align: center;">{r['can_be_plugin']}</td>
                </tr>
        """
        
    html_content += """
            </tbody>
        </table>
        
        <div style="margin-top: 30px; padding: 20px; background: #1e293b; border-right: 5px solid #38bdf8; border-radius: 5px;">
            <h3 style="color: #38bdf8; margin-top: 0;">💎 ملاحظات المحلل السيادي (Sovereign Notes):</h3>
            <ul>
                <li>جميع الملفات التي تستخدم <b>sqlite3</b> تعتبر أهدافاً ذهبية للتحويل إلى Plugins لأنها توفر قدرات "تحقيق جنائي" (Forensic) على قاعدة البيانات.</li>
                <li>الملفات التي تحلل الـ Bull Run ومعدل الأمانة (Honesty) يجب دمجها فوراً لتعزيز قرارات <b>مجلس الحكمة</b>.</li>
                <li>تحويل هذه الملفات سيعطي <b>SovereignLab</b> قوة مراقبة وتحليل غير مسبوقة للبيانات التاريخية والحية.</li>
            </ul>
        </div>
        
        <p style="text-align: center; margin-top: 40px; color: #475569; font-size: 0.9em;">تم إنشاء هذا التقرير آلياً بواسطة ArenaFlows Agent ⚖️</p>
    </div>
    """
    
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    print(f"✅ Reports generated successfully in {DEBUG_DIR}")

if __name__ == "__main__":
    generate_reports()
