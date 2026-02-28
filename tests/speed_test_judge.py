import asyncio
import time
import pandas as pd
import numpy as np
import sys
import os

# إضافة المسار الحالي للمشروع
sys.path.append(os.getcwd())

async def monitor_judge_speed():
    print("🚀 بدء اختبار سرعة الأداء السيادي (Inference Speed Test)...")
    
    try:
        # محاولة استيراد المحرك الأساسي مباشرة لتجاوز مشاكل التبعات في القاضي
        from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
        sovereign = SwingMACD_Sovereign_V4(debug=False)
        
        # إنشاء بيانات وهمية (500 شمعة) لاختبار الجهد
        data = {
            'open': np.random.random(500),
            'high': np.random.random(500),
            'low': np.random.random(500),
            'close': np.random.random(500),
            'volume': np.random.random(500)
        }
        df = pd.DataFrame(data)
        
        print("⏱️ قياس زمن المعالجة الأساسية (Core Engine Latency)...")
        
        # تسخين (Warm-up)
        sovereign.calculate(df.head(100), output_format='dataclass')
        
        start_time = time.time()
        # التنفيذ الفعلي
        results = sovereign.calculate(df, output_format='dataclass')
        end_time = time.time()
        
        duration_ms = (end_time - start_time) * 1000
        print(f"✅ النتيجة: تم الحساب في {duration_ms:.2f} ملي ثانية.")
        
        if duration_ms < 30:
            print("👑 الأداء: سيادي برقي (Excellence - GPU Optimized)")
        elif duration_ms < 100:
            print("⚡ الأداء: سريع (Fast)")
        else:
            print("🐢 الأداء: يحتاج مراجعة (Latency Detected)")

    except Exception as e:
        print(f"❌ فشل الاختبار التقني: {str(e)}")
        print("💡 نصيحة سيادية: تأكد من تشغيل الأمر من جذر المشروع D:\\SovereignCanvas\\arenaflows_v2_city")

if __name__ == "__main__":
    asyncio.run(monitor_judge_speed())
