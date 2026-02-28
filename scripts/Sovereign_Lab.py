import os
import sys
import subprocess
import asyncio
import json
import logging
import aiohttp
import re
from datetime import datetime

# ==============================================================================
# 🏛️🧪 SOVEREIGN FORENSIC LABORATORY (SFL) — THE CORE V1.0
# ==============================================================================
# الوصف: المحرك المركزي لإدارة التحقيقات والامتصاص الذكي للسكربتات.
# المهمة: تحويل السكربتات المشتتة إلى Plugins سيادية مع تدقيق "المحاسب".
# ==============================================================================

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REGISTRY_FILE = os.path.join(PROJECT_ROOT, "data", "lab_plugin_registry.json")
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "arenaflows-code:latest"

logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger("SovereignLab")

class SovereignLab:
    def __init__(self):
        self.registry = self._load_registry()
        os.makedirs(os.path.join(PROJECT_ROOT, "src", "lab_plugins"), exist_ok=True)

    def _load_registry(self):
        if os.path.exists(REGISTRY_FILE):
            with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"plugins": {}}

    def _save_registry(self):
        with open(REGISTRY_FILE, "w", encoding="utf-8") as f:
            json.dump(self.registry, f, indent=4, ensure_ascii=False)

    async def ingest_script(self, script_path):
        """
        امتصاص سكريبت جديد وتحويله إلى Plugin مع تدقيق المحاسب.
        """
        if not os.path.exists(script_path):
            print(f"❌ Error: Script not found at {script_path}")
            return

        print(f"🧬 [SFL] Reading script heart: {os.path.basename(script_path)}...")
        with open(script_path, "r", encoding="utf-8") as f:
            original_code = f.read()

        # المرحلة أ: استخراج القلب وتوليد الـ Plugin
        print("🧠 [OLLAMA] Extracting core logic and generating Sovereign Plugin...")
        plugin_code = await self._ask_ai_to_extract(original_code, os.path.basename(script_path))
        
        if not plugin_code:
            print("❌ Failure: AI failed to extract logic.")
            return

        # المرحلة ب: بروتوكول المحاسب (The Accountant Audit)
        print("⚖️ [ACCOUNTANT] Verifying logic integrity (Original vs Plugin)...")
        is_consistent = await self._accountant_audit(original_code, plugin_code)
        
        if not is_consistent:
            print("🛑 [REJECTED] Logic discrepancy detected by The Accountant. Ingestion denied.")
            return

        # المرحلة ج: الحفظ والتسجيل
        plugin_id = os.path.basename(script_path).replace(".py", "").lower()
        plugin_filename = f"lab_plugin_{plugin_id}.py"
        plugin_path = os.path.join(PROJECT_ROOT, "src", "lab_plugins", plugin_filename)
        
        with open(plugin_path, "w", encoding="utf-8") as f:
            f.write(plugin_code)

        self.registry["plugins"][plugin_id] = {
            "name": plugin_id.upper(),
            "original_file": script_path,
            "plugin_file": plugin_path,
            "registered_at": datetime.now().isoformat(),
            "version": "1.0-AUDITED"
        }
        self._save_registry()
        
        print(f"✅ [SUCCESS] Sovereign Plugin Registered: {plugin_id.upper()}")
        print(f"📍 Location: src/lab_plugins/{plugin_filename}")

    async def _ask_ai_to_extract(self, original_code, filename):
        prompt = rf"""
[INST]
You are The Sovereign Architect. Your mission is to extract the core logic from a legacy script and transform it into a Sovereign Plugin.

Script Name: {filename}
Legacy Code:
{original_code}

RULES FOR EXTRACTION:
1. Identify ALL distinct tools/modes in the script (e.g., Search, PnL Audit, Git Snapshot).
2. Wrap them into a clean, unified interface: `def run_forensic(context: dict) -> dict:`. You MUST use this EXACT name.
3. Use `context.get('mode')` to determine which internal tool to execute.
4. PATH HANDLING: Calculate `project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))`.
5. EXTERNAL CALLS: Use `subprocess.run` for git or system commands.
6. IMPORTS & SYS.PATH: Include ALL required imports at the VERY TOP. You MUST add `project_root` to `sys.path` BEFORE any local imports.
7. NO ASSUMPTIONS: Do NOT assume project-specific modules like `src.core.utils` exist unless you see them in the original code. Use standard `print()` for logging outputs.
8. GENERATIVE TOLERANCE: The `run_forensic` function MUST handle a missing or empty `mode` in the context by performing a "FULL_RECONSTRUCTION" or default action. Do NOT use restrictive `if mode == ...` blocks that prevent all execution if no mode is provided.
9. REGEX PATTERNS: Ensure regex is tolerant of emojis (e.g., 🔺, 🔻, ⚖️). AVOID nested capture groups (e.g., `(Swing (High|Low))`) as they cause unpacking errors. Use non-capturing groups `(?:...)` if nesting is needed. Match patterns like `Swing (High|Low) formed @ ([\d.]+)`.
10. SCOPE: Helper functions must NOT rely on variables defined in `run_forensic` unless they are passed as arguments.
11. OUTPUT RAW PYTHON CODE ONLY. NO MARKDOWN. NO EXPLANATIONS.
[/INST]
"""
        return await self._call_ollama(prompt)

    async def _accountant_audit(self, original_code, plugin_code):
        prompt = f"""
[INST]
You are The Sovereign Accountant (The Auditor).
Your mission is to compare the 'Original Code' and the 'Extracted Plugin' and verify if the core logic and thresholds are IDENTICAL.

Original Code:
{original_code[:3000]}

Extracted Plugin:
{plugin_code}

AUDIT RULES:
1. If the Plugin logic matches the Original intent: Respond with 'CONSISTENT'.
2. If any threshold, multiplier, or filter is missing or changed: Respond with 'DISCREPANCY: [reason]'.
3. Respond with ONLY the status word.
[/INST]
"""
        response = await self._call_ollama(prompt)
        if response and "CONSISTENT" in response.upper():
            return True
        print(f"🔍 [AUDIT LOG] {response}")
        return False

    async def _call_ollama(self, prompt):
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.1, "num_predict": 2000}
                }
                async with session.post(OLLAMA_URL, json=payload, timeout=60) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        text = result.get("response", "").strip()
                        # Clean markdown and common AI chatter
                        text = re.sub(r'```python|```', '', text).strip()
                        # Remove thinking tags if present
                        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL).strip()
                        return text
        except Exception as e:
            logger.error(f"Ollama Connection Error: {e}")
        return None

    async def run_plugin(self, plugin_id, context=None):
        """
        تشغيل Plugin مسجل بصلاحية سيادية.
        """
        if context is None:
            context = {}

        # حقن المسار الرئيسي للمشروع لضمان سلامة المسارات في الـ Plugins
        context['project_root'] = PROJECT_ROOT

        plugin_info = self.registry.get("plugins", {}).get(plugin_id)
        if not plugin_info:
            print(f"❌ Error: Plugin '{plugin_id}' is not registered in the Lab.")
            return

        plugin_file = plugin_info["plugin_file"]
        if not os.path.exists(plugin_file):
            print(f"❌ Error: Plugin file missing at {plugin_file}")
            return

        # إذا لم يتم تحديد mode، نقوم بعرض "بوابة السيادة" لهذا الـ Plugin
        if not context.get('mode'):
            print(f"\n" + "🏛️ " * 15)
            print(f"        SOVEREIGN PORTAL: {plugin_id.upper()}")
            print("🏛️ " * 15 + "\n")
            print(f"   Original Source: {plugin_info['original_file']}")
            print(f"   Registration   : {plugin_info['registered_at']}")
            print("-" * 60)

        try:
            # التحميل الديناميكي للـ Plugin
            import importlib.util
            spec = importlib.util.spec_from_file_location(f"lab.{plugin_id}", plugin_file)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            if hasattr(module, 'run_forensic'):
                results = module.run_forensic(context)
                
                # إذا كانت النتائج تحتوي على قائمة الأوضاع (مساعدة)
                if results and 'modes' in results:
                    print("Available Capabilities (Modes):")
                    for m in results['modes']:
                        print(f"   🔹 [{m['name']}] - {m['description']}")
                    print("\n💡 Usage: run {plugin_id} --mode NAME")
                elif results:
                    print("\n" + "📊 " * 15)
                    print(f"        FORENSIC RESULTS: {plugin_id.upper()}")
                    print("📊 " * 15 + "\n")
                    print(json.dumps(results, indent=4, ensure_ascii=False))
                
                print("\n" + "="*40)
            else:
                print(f"❌ Error: Plugin {plugin_id} does not have 'run_forensic' entry point.")
        except Exception as e:
            print(f"❌ Execution Failure: {e}")

    async def explain_plugin(self, plugin_id):
        """
        طلب استشارة من Ollama لشرح وظيفة الـ Plugin بناءً على كوده الأصلي.
        """
        plugin_info = self.registry.get("plugins", {}).get(plugin_id)
        if not plugin_info:
            print(f"❌ Error: Plugin '{plugin_id}' is not registered.")
            return

        original_file = plugin_info["original_file"]
        if not os.path.exists(original_file):
            print(f"❌ Error: Original script missing at {original_file}")
            return

        print(f"🧐 [CONSULTATION] Consulting The Sovereign Architect about: {plugin_id.upper()}...")
        with open(original_file, "r", encoding="utf-8") as f:
            code = f.read()

        prompt = f"""
[INST]
You are The Sovereign Analyst. 
Task: SCRIPT EXPLANATION.
Provide a clear, concise explanation of what the following script is for and its main capabilities.
Script Name: {plugin_id}

Rules:
1. Respond in BOTH Arabic (First) and English (Second).
2. Focus on "What does this do?" and "Why use it?".
3. Keep it professional and "Sovereign" in tone.
4. DO NOT provide code, only explanation.

Code:
{code[:5000]} # Truncated for prompt limit
[/INST]
"""
        explanation = await self._call_ollama(prompt)
        if explanation:
            print("\n" + "📜 " * 15)
            print(f"        JUDICIAL CONSULTATION: {plugin_id.upper()}")
            print("📜 " * 15 + "\n")
            print(explanation)
            print("\n" + "="*40)
        else:
            print("❌ Failure: AI failed to provide an explanation.")

    def show_lab_status(self):
        print("\n" + "🧪 " * 20)
        print("        🏛️  SOVEREIGN FORENSIC LAB STATUS")
        print("🧪 " * 20 + "\n")
        
        plugins = self.registry.get("plugins", {})
        if not plugins:
            print("⚪ No plugins registered in the Lab yet.")
            print("💡 Usage: python scripts/Sovereign_Lab.py ingest <script_path>")
        else:
            print(f"✅ Total Active Plugins: {len(plugins)}")
            for pid, pdata in plugins.items():
                print(f"   ▶ [{pdata['name']}] - plugin_id: {pid} - {pdata['registered_at'][:10]} | Status: AUDITED")
            
            print("\n🚀 To run a plugin and see its portal:")
            print(f"   Usage: python scripts/Sovereign_Lab.py run <plugin_id>")
            print(f"   Example: python scripts/Sovereign_Lab.py run {list(plugins.keys())[0]}")
        
        print("\n" + "="*40)

if __name__ == "__main__":
    lab = SovereignLab()
    if len(sys.argv) < 2:
        print("Usage: python scripts/Sovereign_Lab.py [status | ingest <path> | run <plugin_id> | snapshot <msg> | use <plugin_id> for what?]")
    else:
        full_command = " ".join(sys.argv).lower()
        
        # التعامل مع الأمر السيادي الاستفساري (Natural Language Query)
        if "use" in sys.argv[1].lower() and "for what" in full_command:
            try:
                # سحب الـ plugin_id الذي يقع عادة في sys.argv[2]
                plugin_id = sys.argv[2].lower()
                asyncio.run(lab.explain_plugin(plugin_id))
            except Exception as e:
                print(f"❌ Error parsing query: {e}")
                print("💡 Usage: python scripts/Sovereign_Lab.py use <plugin_id> for what?")
        
        elif sys.argv[1].lower() == "status":
            lab.show_lab_status()
        elif sys.argv[1].lower() == "ingest" and len(sys.argv) > 2:
            asyncio.run(lab.ingest_script(sys.argv[2]))
        elif sys.argv[1].lower() == "snapshot":
            msg = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "Manual Sovereign Sync"
            # We can use the justice_blade's logic or a direct call
            script_path = os.path.join(PROJECT_ROOT, "scripts", "sovereign_snapshot.py")
            if os.path.exists(script_path):
                subprocess.run([sys.executable, script_path, msg])
            else:
                print("❌ Error: sovereign_snapshot.py not found.")
                
        elif sys.argv[1].lower() == "run" and len(sys.argv) > 2:
            plugin_id = sys.argv[2]
            # تجميع بقية الوسائط في قاموس context بشكل أصح
            context = {}
            i = 3
            while i < len(sys.argv):
                if sys.argv[i].startswith("--"):
                    key = sys.argv[i].lstrip("-")
                    if i + 1 < len(sys.argv) and not sys.argv[i+1].startswith("--"):
                        context[key] = sys.argv[i+1]
                        i += 2
                    else:
                        context[key] = True
                        i += 1
                else:
                    i += 1
            
            asyncio.run(lab.run_plugin(plugin_id, context))
        else:
            print("❌ Invalid command.")
