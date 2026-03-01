import asyncio
import time
import requests
import json
from pathlib import Path
import sys

# Add project root to sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

async def run_forensic(context: dict) -> dict:
    mode = context.get('mode')
    
    if not mode:
        print("🚀 开始执行全重建测试...")
        mode = "full_reconstruction"
    
    if mode == "full_reconstruction":
        await test_ollama_optimized()
    else:
        print(f"未知模式: {mode}")
    
    return {"status": "completed"}

async def test_ollama_optimized():
    url = "http://127.0.0.1:11434/api/chat"
    model = "qwen2.5:latest"
    
    print(f"🚀 开始执行优化的 Ollama 速度测试 (Optimized Context: 2048)...")
    
    prompt = """
    您是主权建筑师。价格为 50000，开盘价为 49500。强制买入。
    仅以 JSON 格式回答：{"decision": "BUY", "confidence": 95, "reasoning": "测试"}
    """
    
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "format": "json",
        "options": {
            "num_ctx": 2048,      # 将上下文从 32k 减少到 2k，以节省 VRAM
            "num_predict": 128,   # 限制响应长度
            "temperature": 0.1    # 确保结果稳定且快速
        }
    }
    
    try:
        print("⏱️ 发送优化请求...")
        start_time = time.time()
        
        response = requests.post(url, json=payload, timeout=60)
        
        end_time = time.time()
        duration = (end_time - start_time) * 1000
        
        if response.status_code == 200:
            result = response.json()
            content = result['message']['content']
            print(f"✅ Ollama 响应: {content}")
            print(f"✅ 新响应时间: {duration:.2f} 毫秒.")
            
            total_duration = result.get('total_duration', 0) / 1e6 # ns to ms
            load_duration = result.get('load_duration', 0) / 1e6
            eval_duration = result.get('eval_duration', 0) / 1e6
            
            if total_duration > 0:
                print(f"📊 引擎详情: 加载={load_duration:.1f}ms, 评估={eval_duration:.1f}ms")
        else:
            print(f"❌ 请求失败: 状态码 {response.status_code}")
            
    except Exception as e:
        print(f"❌ 错误: {str(e)}")

if __name__ == "__main__":
    asyncio.run(run_forensic({}))