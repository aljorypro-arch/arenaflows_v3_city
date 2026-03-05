import os
import json
import numpy as np

def analyze_v4_truth():
    data_dir = "data/validity_test"
    modes = ["A", "B", "C", "D"]
    report = "# 🏛️ تقرير صدق إشارات V4 الهيكلية (Sovereign Truth Report)\n\n"
    report += "تم تحليل أداء المحرك V4 في حالات `ZIGZAG_BULL` خلال أسبوعين باستخدام 4 محفزات دخول مختلفة مع تتبع لمدة **24 ساعة (1440 دقيقة)**.\n\n"
    
    table = "| المحفز | عدد الصفقات | متوسط الربح (24س) | أقصى ربح | أقصى تراجع | نسبة النجاح (>0) |\n"
    table += "|:---|:---:|:---:|:---:|:---:|:---:|\n"
    
    descriptions = {
        "A": "دخول فوري (نقطة الصفر)",
        "B": "انعكاس الهيستوجرام",
        "C": "أول قمة High Swing",
        "D": "تقاطع الماكد"
    }

    results_summary = []

    for mode in modes:
        filepath = os.path.join(data_dir, f"v4_truth_ZIGZAG_BULL_{mode}.json")
        if not os.path.exists(filepath): continue
        
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        if not data:
            table += f"| {mode} - {descriptions[mode]} | 0 | - | - | - | - |\n"
            continue
            
        returns = []
        max_ups = []
        max_downs = []
        
        for entry in data:
            entry_price = entry['entry_price']
            curve = entry['price_curve']
            
            if not curve: continue
            
            # الربح النهائي بعد 6 ساعات
            final_return = (curve[-1] - entry_price) / entry_price * 100
            returns.append(final_return)
            
            # أقصى ربح خلال الـ 6 ساعات
            max_p = max(curve)
            max_up = (max_p - entry_price) / entry_price * 100
            max_ups.append(max_up)
            
            # أقصى تراجع خلال الـ 6 ساعات
            min_p = min(curve)
            max_down = (min_p - entry_price) / entry_price * 100
            max_downs.append(max_down)
            
        success_rate = len([r for r in returns if r > 0]) / len(returns) * 100
        avg_return = np.mean(returns)
        avg_max_up = np.mean(max_ups)
        avg_max_down = np.mean(max_downs)
        
        table += f"| {mode} - {descriptions[mode]} | {len(returns)} | {avg_return:.2f}% | {avg_max_up:.2f}% | {avg_max_down:.2f}% | {success_rate:.1f}% |\n"
        
        results_summary.append({
            "mode": mode,
            "success_rate": success_rate,
            "avg_return": avg_return
        })

    report += table + "\n\n"
    
    # التحليل النهائي
    best_mode = max(results_summary, key=lambda x: x['success_rate']) if results_summary else None
    
    report += "## 🧠 الاستنتاج السيادي\n\n"
    if best_mode:
        report += f"بناءً على البيانات، المحفز **[{best_mode['mode']}]** هو الأفضل من حيث نسبة النجاح في تأكيد إشارة V4.\n"
    
    report += "\n### 📝 التوصيات:\n"
    report += "- استخدام V4 كفلتر هيكلي (Structure Filter) على فريمات كبيرة.\n"
    report += "- الاعتماد على v13 في تنفيذ الدخول الدقيق (Execution) لتقليل التراجع (Drawdown).\n"
    
    output_path = "docs/v4_truth_report.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f'<div dir="rtl">\n\n{report}\n\n</div>')
        
    print(f"✅ تم إنشاء التقرير في: {output_path}")

if __name__ == "__main__":
    analyze_v4_truth()
