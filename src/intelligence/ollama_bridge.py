import aiohttp
import json
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger("ArenaFlows.Intel.Ollama")

class LocalOllamaBridge:
    """
    الجسر المحلي للذكاء الاصطناعي (Local Ollama Bridge).
    يتصل بـ Ollama محلياً (localhost:11434) لتوليد الكود والمساعدة.
    """
    def __init__(self, model: str = "deepseek-coder:latest", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url
        self.api_generate = f"{base_url}/api/generate"
    
    async def ask(self, prompt: str, system_prompt: str = "") -> str:
        """
        إرسال استفسار للموديل المحلي.
        """
        try:
            full_prompt = f"{system_prompt}\n\nUser: {prompt}\nAssistant:"
            payload = {
                "model": self.model,
                "prompt": full_prompt,
                "stream": False
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.api_generate, json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get("response", "").strip()
                    else:
                        logger.error(f"❌ خطأ في Ollama: {response.status}")
                        return f"Error: Ollama returned {response.status}"
                        
        except Exception as e:
            logger.error(f"❌ فشل الاتصال بـ Ollama: {e}")
            return f"Error: Failed to connect to Ollama ({e})"

    async def generate_strategy(self, description: str) -> str:
        """
        توليد استراتيجية ArenaScript بناءً على وصف طبيعي.
        """
        system_prompt = """You are an expert ArenaScript developer. 
        Your job is to convert natural language descriptions into valid ArenaScript code.
        
        Rules:
        1. Start with 'Strategy "Name"'.
        2. Define 'Timeframe: ...'.
        3. Use 'ta.rsi', 'ta.ema', etc. for indicators.
        4. Use 'if ... then ... else ...' for logic.
        5. Use 'intent(...)' to signal actions.
        6. Do NOT include markdown ticks (```). Just pure code.
        """
        
        prompt = f"Write an ArenaScript strategy for: {description}"
        return await self.ask(prompt, system_prompt)
