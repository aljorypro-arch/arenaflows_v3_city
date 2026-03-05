
import asyncio
import time
import requests
import json

async def test_ollama_hot_speed():
    url = "http://127.0.0.1:11434/api/chat"
    model = "qwen2.5:latest"
    
    print(f"🚀 بدء اختبار 'الحالة الساخنة' (Hot VRAM Test) لموديل {model}...")
    
    prompt = """
    أنت قاضي سيادي. السعر 50000. الاتجاه BUY.
    أجب بصيغة JSON فقط: {"decision": "BUY", "confidence": 95}
    """
    
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "format": "json",
        "options": {
            "num_ctx": 2048,
            "num_predict": 64
        },
        "keep_alive": "10m" # إبقاء الموديل ساكناً في الذاكرة لمدة 10 دقائق
    }
    
    for i in range(1, 4):
        print(f"\n🔄 محاولة رقم ({i})...")
        try:
            start_time = time.time()
            response = requests.post(url, json=payload, timeout=60)
            end_time = time.time()
            
            duration = (end_time - start_time) * 1000
            
            if response.status_code == 200:
                result = response.json()
                load_dur = result.get('load_duration', 0) / 1e6
                eval_dur = result.get('eval_duration', 0) / 1e6
                
                print(f"✅ زمن الاستجابة الإجمالي: {duration:.2f}ms")
                print(f"📊 التحميل (Load): {load_dur:.1f}ms | الاستجابة (Eval): {eval_dur:.1f}ms")
                
                if load_dur < 100 and i > 1:
                    print("👑 تأكيد سيادي: الموديل ساخن (Hot VRAM) ويعمل بكفاءة الـ GPU!")
            else:
                print(f"❌ خطأ {response.status_code}")
                
        except Exception as e:
            print(f"❌ خطأ: {e}")
        
        await asyncio.sleep(1) # راحة قصيرة بين المحاولات

if __name__ == "__main__":
    asyncio.run(test_ollama_hot_speed())
