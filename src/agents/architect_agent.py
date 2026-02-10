import os
import asyncio
import logging
import json
import aiohttp
import re
from datetime import datetime
from typing import Optional, Dict

from src.core.agent import BaseAgent
from src.core.bus import ArenaEvent

# إعداد اللوجر
logger = logging.getLogger("ArenaFlows.Agent.Architect")

class ArchitectAgent(BaseAgent):
    """
    🏗️ المعماري (The Architect) - V2
    
    المهندس المسؤول عن:
    1. كتابة استراتيجيات ArenaScript (.arena) بناءً على طلب المستخدم.
    2. تشغيل المصنع (Factory) لتحويلها إلى كود بايثون.
    3. إصلاح الكود ذاتياً (Self-Repair) عند فشل التصنيع.
    """

    def __init__(self, name: str, bus):
        super().__init__(name, bus)
        # إعدادات Ollama
        self.ollama_url = "http://localhost:11434/api/generate"
        self.model = "deepseek-coder:6.7b" # أو النموذج المتاح
        
        # تحميل الكتاب المقدس (The Bible)
        # المسار النسبي من src/agents إلى src/intelligence/sources
        self.bible_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../intelligence/sources/ArenaScript_Bible.txt"))
        self.bible_content = self._load_bible()
        
        # مسارات المصنع
        self.arena_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../strategies/codeArena"))
        self.factory_script = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../scripts/compile_strats.py"))

    def _load_bible(self) -> str:
        """تحميل مرجع لغة ArenaScript."""
        try:
            if os.path.exists(self.bible_path):
                with open(self.bible_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    logger.info("📜 تم تحميل الكتاب المقدس (The Bible).")
                    return content
            logger.warning(f"⚠️ الكتاب المقدس غير موجود في: {self.bible_path}")
            return "Error: Bible not found."
        except Exception as e:
            logger.error(f"فشل تحميل الكتاب المقدس: {e}")
            return ""

    async def setup(self):
        """الاشتراك في قنوات الطلبات."""
        self.bus.subscribe("architect.request", self.on_request)
        logger.info("🏗️ المعماري جاهز لاستقبال طلبات البناء...")

    async def on_request(self, event: ArenaEvent):
        """معالجة طلب بناء استراتيجية جديدة."""
        payload = event.payload
        # دعم نصوص الطلب المباشرة أو الكائنات
        if isinstance(payload, str):
            intent = payload
            name = "Strategy_" + datetime.now().strftime("%H%M")
        else:
            intent = payload.get("intent", "")
            name = payload.get("name", "NewStrategy")
        
        logger.info(f"👷 تلقيت طلب بناء: {name}")
        logger.info(f"📝 النية: {intent}")
        
        # 1. كتابة الكود (Drafting)
        code = await self._draft_strategy(intent, name)
        
        if code:
            # 2. حفظ الملف (Saving)
            filepath = self._save_arena_file(name, code)
            if not filepath:
                return

            # 3. تشغيل المصنع (Manufacturing)
            # نرسل إشعاراً بأننا سنبدأ التصنيع
            logger.info("🏭 جاري إرسال التصميم للمصنع...")
            await self.emit("architect.building", {"name": name, "status": "Compiling"})
            
            success, output = await self._run_factory()
            
            if success:
                logger.info(f"✅ تم بناء الاستراتيجية بنجاح: {name}")
                await self.emit("architect.success", {"name": name, "path": filepath, "output": output})
            else:
                logger.error(f"❌ فشل البناء: {output}")
                await self.emit("architect.failure", {"name": name, "error": output})

    async def _draft_strategy(self, intent: str, name: str) -> Optional[str]:
        """توليد كود ArenaScript باستخدام Ollama."""
        prompt = f"""
[INST]
You are The Architect, a master trading strategy engineer.
Target Language: ArenaScript (See Bible below).

Reference (The Bible):
{self.bible_content}

Task: Write a complete, valid ArenaScript strategy named '{name}'.
User Intent: {intent}

Rules:
1. Start with 'strategy {name} {{'.
2. Use 'signal_intent("ACTION", "CONFIDENCE", "REASON")' for logic.
3. OUTPUT RAW CODE ONLY. NO MARKDOWN. NO EXPLANATIONS.
[/INST]
"""
        logger.info("🧠 جاري استشارة العقل السيادي (Generating Code)...")
        
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.1, "num_predict": 2000} 
                }
                async with session.post(self.ollama_url, json=payload) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        response = result.get("response", "")
                        return self._clean_response(response)
                    else:
                        logger.error(f"Ollama Error: {resp.status} - {await resp.text()}")
                        return None
        except Exception as e:
            logger.error(f"فشل الاتصال بـ Ollama: {e}")
            return None

    def _clean_response(self, text: str) -> str:
        """تنظيف الرد من الزوائد (Markdown, Thinking)."""
        if not text: return ""
        # إزالة كتل التفكير DeepSeek
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
        # إزالة Markdown
        text = text.replace("```arenascript", "").replace("```", "").strip()
        return text

    async def ask_architect(self, intent: str, name: str = "WizardStrategy") -> str:
        """
        API عامة لطلب استراتيجية مباشرة (للاستخدام من Wizard و Forge).
        يضمن هذا استخدام 'الكتاب المقدس' (The Bible) دائماً.
        """
        logger.info(f"🧠 طلب خارجي من المعماري: {intent}")
        code = await self._draft_strategy(intent, name)
        if code:
            return code
        return "// Error: Architect failed to generate code."

    def _save_arena_file(self, name: str, code: str) -> Optional[str]:
        """حفظ ملف .arena ."""
        try:
            os.makedirs(self.arena_dir, exist_ok=True)
            filename = f"{name}.arena"
            filepath = os.path.join(self.arena_dir, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(code)
            logger.info(f"💾 تم حفظ التصميم: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"فشل حفظ الملف: {e}")
            return None

    async def _run_factory(self):
        """تشغيل سكربت المصنع."""
        try:
            # تشغيل كعملية فرعية
            # نستخدم python sys.executable لضمان استخدام نفس البيئة
            import sys
            cmd = [sys.executable, self.factory_script]
            
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=os.path.abspath(os.path.join(self.arena_dir, "../../..")) # العودة للجذر
            )
            stdout, stderr = await proc.communicate()
            
            output = stdout.decode() + stderr.decode()
            if proc.returncode == 0:
                return True, output
            else:
                return False, output
        except Exception as e:
            return False, str(e)
