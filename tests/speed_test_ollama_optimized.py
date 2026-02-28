
import asyncio
import time
import requests
import json

async def test_ollama_optimized():
    url = "http://127.0.0.1:11434/api/chat"
    model = "qwen2.5:latest"
    
    print(f"🚀 بدء اختبار سرعة Ollama المُحسن (Optimized Context: 2048)...")
    
    prompt = """
    أنت قاضي سيادي. السعر 50000، سعر الافتتاح 49500. الاتجاه الإلزامي BUY.
    أجب بصيغة JSON فقط: {"decision": "BUY", "confidence": 95, "reasoning": "Test"}
    """
    
    # تحسين خيارات الـ Context والـ GPU
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "format": "json",
        "options": {
            "num_ctx": 2048,      # خفض السياق من 32k إلى 2k لتوفير الـ VRAM
            "num_predict": 128,   # تقييد طول الرد
            "temperature": 0.1    # لضمان ثبات النتيجة وسرعتها
        }
    }
    
    try:
        print("⏱️ إرسال الطلب المُحسن...")
        start_time = time.time()
        
        response = requests.post(url, json=payload, timeout=60)
        
        end_time = time.time()
        duration = (end_time - start_time) * 1000
        
        if response.status_code == 200:
            result = response.json()
            content = result['message']['content']
            print(f"✅ استجابة Ollama: {content}")
            print(f"✅ زمن الاستجابة الجديد: {duration:.2f} ملي ثانية.")
            
            # محاولة جلب معلومات الإحصائيات إذا كانت متوفرة
            total_duration = result.get('total_duration', 0) / 1e6 # ns to ms
            load_duration = result.get('load_duration', 0) / 1e6
            eval_duration = result.get('eval_duration', 0) / 1e6
            
            if total_duration > 0:
                print(f"📊 تفاصيل المحرك: التحميل={load_duration:.1f}ms, التقييم={eval_duration:.1f}ms")
        else:
            print(f"❌ فشل الطلب: كود {response.status_code}")
            
    except Exception as e:
        print(f"❌ خطأ: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_ollama_optimized())
