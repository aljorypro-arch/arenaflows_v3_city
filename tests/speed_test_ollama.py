
import asyncio
import time
import requests
import json

async def test_ollama_speed():
    url = "http://127.0.0.1:11434/api/chat"
    model = "qwen2.5:latest"
    
    print(f"🚀 بدء اختبار سرعة Ollama (Model: {model})...")
    
    prompt = """
    أنت قاضي سيادي. السعر 50000، سعر الافتتاح 49500. الاتجاه الإلزامي BUY.
    أجب بصيغة JSON فقط: {"decision": "BUY", "confidence": 95, "reasoning": "Test"}
    """
    
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "format": "json"
    }
    
    try:
        print("⏱️ إرسال الطلب إلى Ollama...")
        start_time = time.time()
        
        response = requests.post(url, json=payload, timeout=30)
        
        end_time = time.time()
        duration = (end_time - start_time) * 1000
        
        if response.status_code == 200:
            result = response.json()
            content = result['message']['content']
            print(f"✅ استجابة Ollama: {content}")
            print(f"✅ زمن الاستجابة: {duration:.2f} ملي ثانية.")
            
            if duration < 500:
                print("👑 الأداء: سيادي خارق (Instant GPU Inference)")
            elif duration < 2000:
                print("⚡ الأداء: مقبول (Standard Inference)")
            else:
                print("🐢 الأداء: بطيء (Latency/CPU detected)")
        else:
            print(f"❌ فشل الطلب: كود {response.status_code}")
            
    except Exception as e:
        print(f"❌ خطأ في الاتصال بـ Ollama: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_ollama_speed())
