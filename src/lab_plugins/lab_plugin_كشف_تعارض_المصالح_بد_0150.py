import os
import re
from datetime import datetime

def run_forensic(context: dict) -> dict:
    """
    🏛️ تحليل تعارض المصالح بدقة: يقارن إشارات القضاة بقرار المحكمة النهائي.
    وهذا هو التحليل "ما بين السطور" الذي يكشف عن الفرص الضائعة بسبب اعتراض المحكمة.
    """
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    log_path = os.path.join(project_root, "logs", "reign_v4_live_flashback.log")
    
    if not os.path.exists(log_path):
        return {"error": "Log file not found"}

    with open(log_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Matching Judge signal then the Decree
    judge_matches = list(re.finditer(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) \| .*Agent\.(Judge_\w+) \| INFO \| \[.*\] ⚖️ Mandatory Direction: (BUY|SELL|HOLD)', content))
    decree_matches = list(re.finditer(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) \| .*Court\.V2 \| INFO \| ⚪ Sovereign Decree: (WAIT|BUY|SELL)', content))
    
    vetoes = []
    total_signals = 0
    
    for jm in judge_matches:
        j_time = jm.group(1)
        j_name = jm.group(2)
        j_dir = jm.group(3)
        
        if j_dir == "HOLD": continue
        
        total_signals += 1
        # Find the first decree after this signal's position
        found_decree = False
        for dm in decree_matches:
            if dm.start() > jm.end():
                d_dir = dm.group(2)
                # If Judge says BUY/SELL but Court says WAIT or the opposite direction
                if d_dir != j_dir:
                    vetoes.append({
                        "الوقت": j_time,
                        "القاضي": j_name,
                        "رأي_القاضي": j_dir,
                        "قرار_المحكمة": d_dir
                    })
                found_decree = True
                break
    
    veto_rate = (len(vetoes) / total_signals * 100) if total_signals > 0 else 0
    
    return {
        "تقرير_التعارض_الاستراتيجي": f"تم رصد {len(vetoes)} حالة تعارض (فيتو) من أصل {total_signals} قرار اتخذه القضاة",
        "نسبة_الفيتو_Veto_Rate": f"{veto_rate:.2f}%",
        "أهم_التعارضات_المكتشفة": vetoes[:10],
        "ملاحظة": "هذا التقرير يقرأ 'ما بين السطور' ليكشف لماذا لم يتم دخول بعض الصفقات رغم وضوح الاتجاه لدى القاضي."
    }