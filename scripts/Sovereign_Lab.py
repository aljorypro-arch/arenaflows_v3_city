import os
import sys
import subprocess
import traceback
import asyncio
import json
import logging
import aiohttp
import re
import io
import json
from datetime import datetime
from aiohttp import web

# ==============================================================================
# 🛠️ TERMINAL ENCODING ENFORCEMENT (For Arabic Support)
# ==============================================================================
if sys.platform == "win32":
    # Force UTF-8 in Windows Terminal/CMD
    os.system('chcp 65001 > nul')
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')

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

    async def ingest_script(self, script_path, method="legacy"):
        """
        امتصاص سكريبت جديد وتحويله إلى Plugin.
        الطرق المتاحة: legacy (مباشر), mot (خريطة المنطق).
        """
        if not os.path.exists(script_path):
            print(f"❌ Error: Script not found at {script_path}")
            return

        print(f"🧬 [SFL] Reading script heart: {os.path.basename(script_path)} [Method: {method.upper()}]...")
        with open(script_path, "r", encoding="utf-8") as f:
            original_code = f.read()

        logic_map = None
        if method == "mot":
            # المرحلة 0: استخراج خريطة المنطق (Modularization of Thoughts)
            print("🧠 [MOT] Generating Reasoning Graph (Logic Map)...")
            logic_map = await self._generate_logic_map(original_code, os.path.basename(script_path))
            if not logic_map:
                print("⚠️ [MOT] Failed to generate logic map. Falling back to legacy extraction...")
                method = "legacy"
            else:
                print("✅ [MOT] Logic Map Secured.")

        # المرحلة أ: استخراج القلب وتوليد الـ Plugin
        print(f"🧠 [OLLAMA] Extracting core logic using {method.upper()} protocol...")
        plugin_code = await self._ask_ai_to_extract(original_code, os.path.basename(script_path), logic_map=logic_map)
        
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
            "version": "1.0-AUDITED",
            "extraction_method": method
        }
        self._save_registry()
        
        print(f"✅ [SUCCESS] Sovereign Plugin Registered: {plugin_id.upper()} ({method})")
        print(f"📍 Location: src/lab_plugins/{plugin_filename}")

    async def _generate_logic_map(self, original_code, filename):
        """
        Modularization of Thoughts (MoT): Extract the reasoning graph.
        """
        prompt = f"""
[INST]
You are The Sovereign Logic Architect. 
Your task is to analyze the provided code and extract its 'Reasoning Graph' (Logic Map) before any code generation happens.

Script Name: {filename}
Code:
{original_code[:5000]}

MISSION:
Break down the complex logic into a structured Logic Map.
Identify:
1. INPUTS: What data does this script require?
2. REASONING NODES: List the logical steps/checkpoints (e.g., 'Verify OHLCV integrity', 'Calculate Swing Highs').
3. DECISION EDGES: What conditions lead to what actions?
4. OUTPUTS: What is the final result/action?

FORMAT: Provide a structured bullet-point list in Arabic. 
Do NOT output code. Focus on the 'WHY' and 'HOW' of the logic.
[/INST]
"""
        return await self._call_ollama(prompt)

    async def _ask_ai_to_extract(self, original_code, filename, logic_map=None):
        logic_context = ""
        if logic_map:
            logic_context = f"\nFOLLOW THIS LOGIC MAP (MoT):\n{logic_map}\n"

        prompt = rf"""
[INST]
You are The Sovereign Architect. Your mission is to extract the core logic from a legacy script and transform it into a Sovereign Plugin.
{logic_context}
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

    def _pre_flight_safety_check(self, plugin_code):
        """
        Iron Sandbox: Scan plugin code for unauthorized operations.
        """
        forbidden_patterns = [
            (r'os\.remove', "File deletion detected"),
            (r'shutil\.rmtree', "Directory deletion detected"),
            (r'import\s+src\.core', "Direct core system manipulation"),
            (r'from\s+src\.core', "Direct core system manipulation"),
            (r'subprocess\.run\s*\(.*(rm\s|del\s|format\s)', "Destructive system command"),
        ]
        
        for pattern, reason in forbidden_patterns:
            if re.search(pattern, plugin_code, re.IGNORECASE):
                return False, reason
        return True, "Safe"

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
        # Iron Sandbox: Safety Protocol
        with open(plugin_file, "r", encoding="utf-8") as f:
            plugin_code = f.read()
        
        is_safe, reason = self._pre_flight_safety_check(plugin_code)
        if not is_safe:
            print(f"🛑 [IRON SANDBOX] Execution blocked: {reason}")
            return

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
            import traceback
            err_msg = traceback.format_exc()
            print(f"❌ Execution Failure: {e}")
            print("🔧 [SFL] Initiating Autonomous Repair (Self-Heal)...")
            await self._self_heal_plugin(plugin_id, plugin_file, err_msg, context)

    async def _self_heal_plugin(self, plugin_id, plugin_file, error_trace, context):
        """
        Self-Heal: Use AI to fix a failing plugin.
        """
        if context.get("_healed"):
            print(f"❌ [HEAL FAILED] Plugin {plugin_id} failed again after repair. Stopping to prevent loop.")
            return

        with open(plugin_file, "r", encoding="utf-8") as f:
            current_code = f.read()

        prompt = rf"""
[INST]
You are The Sovereign Surgeon (Autonomous Repair System).
A Sovereign Plugin has failed during execution. Your mission is to FIX the code accurately.

Plugin ID: {plugin_id}
Error Traceback:
{error_trace}

Current Code:
{current_code}

RULES FOR REPAIR:
1. Fix the error while PRESERVING the original logic.
2. Ensure ALL rules from the Architect (Path handling, sys.path, raw code output) are still followed.
3. OUTPUT RAW REPAIRED PYTHON CODE ONLY. NO MARKDOWN. NO EXPLANATIONS.
[/INST]
"""
        fixed_code = await self._call_ollama(prompt)
        if fixed_code and "def run_forensic" in fixed_code:
            with open(plugin_file, "w", encoding="utf-8") as f:
                f.write(fixed_code)
            print(f"✅ [SUCCESS] Plugin {plugin_id} repaired. Retrying execution...")
            # Retry once
            await self.run_plugin(plugin_id, {**context, "_healed": True})
        else:
            print(f"❌ [HEAL FAILED] AI unable to generate a valid fix for {plugin_id}.")

    async def archive_original(self, plugin_id=None):
        """
        نقل الملفات الأصلية للـ Plugins المسجلة إلى مجلد الأرشفة relicts/based_plugin.
        """
        archive_dir = os.path.join(PROJECT_ROOT, "relicts", "based_plugin")
        os.makedirs(archive_dir, exist_ok=True)
        
        plugins_to_archive = []
        if plugin_id:
            if plugin_id in self.registry.get("plugins", {}):
                plugins_to_archive.append(plugin_id)
            else:
                print(f"❌ Error: Plugin '{plugin_id}' not found.")
                return
        else:
            plugins_to_archive = list(self.registry.get("plugins", {}).keys())

        moved_count = 0
        for pid in plugins_to_archive:
            pdata = self.registry["plugins"][pid]
            orig_path = pdata.get("original_file")
            
            if not orig_path:
                continue

            # Path check
            full_orig = os.path.join(PROJECT_ROOT, orig_path) if not os.path.isabs(orig_path) else orig_path
            
            if not os.path.exists(full_orig):
                # Maybe already moved?
                filename = os.path.basename(orig_path)
                if os.path.exists(os.path.join(archive_dir, filename)):
                    rel_archive = os.path.join("relicts", "based_plugin", filename).replace("\\", "/")
                    if pdata["original_file"] != rel_archive:
                        pdata["original_file"] = rel_archive
                        # Wait, we need to save registry later
                        moved_count += 0.1 # dummy to trigger save
                continue

            abs_orig = os.path.abspath(full_orig)
            
            # Skip if already in safe folders
            if "src\\lab_plugins" in abs_orig or "relicts\\based_plugin" in abs_orig or "src/lab_plugins" in abs_orig or "relicts/based_plugin" in abs_orig:
                continue

            filename = os.path.basename(abs_orig)
            dest_path = os.path.join(archive_dir, filename)
            
            try:
                import shutil
                shutil.move(abs_orig, dest_path)
                pdata["original_file"] = os.path.join("relicts", "based_plugin", filename).replace("\\", "/")
                print(f"📦 Archived: {pid} -> {pdata['original_file']}")
                moved_count += 1
            except Exception as e:
                print(f"❌ Error archiving {pid}: {e}")

        if moved_count > 0:
            self._save_registry()
            print(f"✅ Mission Complete: Archive vault updated.")
        else:
            print("✨ All original sources are already in secure locations.")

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

    async def start_web_server(self, host='127.0.0.1', port=5000):
        """
        The Gateway: Launch the web-based Sovereign Portal.
        """
        app = web.Application()
        app.router.add_get('/', self._handle_index)
        app.router.add_post('/api/cmd', self._handle_api_cmd)
        app.router.add_get('/api/status', self._handle_api_status)
        
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, host, port)
        
        print("\n" + "🌐 " * 15)
        print(f"        SOVEREIGN PORTAL ONLINE")
        print(f"   URL: http://{host}:{port}")
        print("🌐 " * 15 + "\n")
        
        await site.start()
        # Keep alive
        while True:
            await asyncio.sleep(3600)

    async def _handle_index(self, request):
        portal_path = os.path.join(PROJECT_ROOT, "src", "lab_plugins", "lab_portal.html")
        if os.path.exists(portal_path):
            with open(portal_path, "r", encoding="utf-8") as f:
                content = f.read()
            return web.Response(text=content, content_type='text/html')
        return web.Response(text="<h1>❌ Lab Portal File Missing</h1>", content_type='text/html')

    async def _handle_api_status(self, request):
        return web.json_response({
            "plugins": self.registry.get("plugins", {}),
            "registered_at": datetime.now().isoformat()
        })

    async def _handle_api_cmd(self, request):
        try:
            data = await request.json()
        except:
            return web.json_response({"error": "Invalid JSON"}, status=400)
            
        cmd_type = data.get("type", "run")
        plugin_id = data.get("plugin_id")
        query = data.get("query")
        context = data.get("context", {})

        # Redirect stdout to capture plugin output
        stdout_capture = io.StringIO()
        original_stdout = sys.stdout
        sys.stdout = stdout_capture
        
        try:
            if cmd_type == "run" and plugin_id:
                await self.run_plugin(plugin_id, context)
            elif cmd_type == "find" and query:
                await self.find_plugin(query)
            elif cmd_type == "status":
                self.show_lab_status()
            elif cmd_type == "explain" and plugin_id:
                await self.explain_plugin(plugin_id)
            else:
                print("❌ Invalid API Command")
        except Exception as e:
            print(f"❌ API Execution Error: {e}")
        finally:
            sys.stdout = original_stdout

        return web.json_response({
            "output": stdout_capture.getvalue(),
            "timestamp": datetime.now().isoformat()
        })

    async def find_plugin(self, query):
        """
        Semantic Search: Find plugins based on natural language intent.
        """
        print(f"🔍 [SEARCH] Searching for Sovereign Tools matching: '{query}'...")
        
        plugin_summaries = []
        for pid, pdata in self.registry.get("plugins", {}).items():
            plugin_summaries.append(f"- ID: {pid}, Name: {pdata['name']}, Original: {os.path.basename(pdata['original_file'])}")
        
        prompt = f"""
[INST]
You are The Sovereign Librarian (The Knowledge Navigator). 

Task: SEMANTIC PLUGIN SEARCH & SYSTEM GUIDANCE.
Candidate Plugins Registered in Lab:
{chr(10).join(plugin_summaries)}

Query: {query}

MISSION RULES:
1. If the user asks general questions like "What can you do?" or "How to use you?", don't say "No tools found". Instead, provide a SOVEREIGN OVERVIEW of the Lab's capabilities (Ingestion, Forensic Analysis, Plugin Execution) and list the available tools as your "Active Powers".
2. If specific tools match, list them with clear, professional reasons.
3. If none match but the user is asking for help, explain the command syntax: `ingest <path>`, `run <id>`, `explain <id>`.
4. Tone: Highly professional, helpful, and "Sovereign".
5. Language: Response MUST be in ARABIC.
[/INST]
"""
        result = await self._call_ollama(prompt)
        if result:
            print("\n" + "📂 " * 15)
            print("        SEARCH RESULTS")
            print("📂 " * 15 + "\n")
            print(result)
            print("\n" + "="*40)

    async def consult_paths(self, paths):
        """
        Sovereign Consultant: Analyze directories and suggest tools or offer to build new ones.
        """
        print(f"🧐 [CONSULT] Initiating Sovereign Stratos Analysis...")
        
        context_data = []
        for path in paths:
            abs_path = os.path.join(PROJECT_ROOT, path) if not os.path.isabs(path) else path
            if not os.path.exists(abs_path):
                continue
                
            if os.path.isdir(abs_path):
                files = os.listdir(abs_path)
                context_data.append(f"Directory: {path} (Contains {len(files)} files)")
                for f in files[:5]: # Sample top 5
                    f_path = os.path.join(abs_path, f)
                    if f.endswith('.log'):
                        try:
                            with open(f_path, 'r', encoding='utf-8') as lg:
                                head = [lg.readline().strip() for _ in range(3)]
                                context_data.append(f"  - FILE: {f} (LOG Sample: {head})")
                        except: pass
                    elif f.endswith('.db'):
                        try:
                            import sqlite3
                            conn = sqlite3.connect(f_path)
                            cursor = conn.cursor()
                            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                            tables = [t[0] for t in cursor.fetchall()]
                            context_data.append(f"  - FILE: {f} (SQLITE DB Tables: {tables})")
                            conn.close()
                        except: pass
                    else:
                        context_data.append(f"  - FILE: {f} ({os.path.getsize(f_path)} bytes)")

        # Prepare Plugin list for AI
        plugin_list = []
        for pid, pdata in self.registry.get("plugins", {}).items():
            plugin_list.append(f"- {pid}: {pdata['name']}")

        prompt = f"""
[INST]
You are The Sovereign AI Strategist (The Consultant). 
Your task is to analyze the user's data environment and propose a forensic investigation plan using the available Sovereign Lab Plugins.

PATH CONTEXT:
{chr(10).join(context_data)}

AVAILABLE PLUGINS (HEARTS):
{chr(10).join(plugin_list)}

MISSION:
1. Match existing plugins to the data found. 
2. If match found: Explain HOW and WHY to use those specific plugins.
3. If NO match found: Express deep regret in a Sovereign tone ("بكل أسف لا توجد أداة حالية تناسب هذا النمط من البيانات").
4. If no match, PROACTIVELY ask the user: "لكن وش تبي تعرف؟" and explain that you can BUILD a new tool specifically for this objective if they define it.
5. Provide a summary of the suggested approach.

FORMAT: Response MUST be in ARABIC. Keep it professional, strategic, and "Sovereign".
[/INST]
"""
        result = await self._call_ollama(prompt)
        if result:
            print("\n" + "🔮 " * 15)
            print("        SOVEREIGN STRATOS REPORT")
            print("🔮 " * 15 + "\n")
            print(result)
            print("\n💡 Tip: Use 'python scripts/Sovereign_Lab.py forge <path> \"Your Objective\"' to build it!")
            print("\n" + "="*40)

    async def forge_plugin(self, target_path, objective):
        """
        Sovereign Forge: Build a complete plugin on-the-fly based on data sample and objective.
        """
        abs_path = os.path.join(PROJECT_ROOT, target_path) if not os.path.isabs(target_path) else target_path
        if not os.path.exists(abs_path):
            print(f"❌ Error: Data source not found at {target_path}")
            return

        print(f"⚒️ [FORGE] Forging new Sovereign Tool for objective: '{objective}'...")
        print(f"📂 [FORGE] Analyzing source material: {os.path.basename(target_path)}...")

        # Sample data
        data_sample = ""
        if os.path.isfile(abs_path):
            if abs_path.endswith('.db'):
                import sqlite3
                conn = sqlite3.connect(abs_path)
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = [t[0] for t in cursor.fetchall()]
                schema_info = []
                for t in tables[:3]:
                    cursor.execute(f"PRAGMA table_info({t});")
                    cols = [c[1] for c in cursor.fetchall()]
                    schema_info.append(f"Table {t}: {cols}")
                data_sample = f"SQLite DB Schema: {schema_info}"
                conn.close()
            else:
                try:
                    with open(abs_path, 'r', encoding='utf-8') as f:
                        data_sample = "".join([f.readline() for _ in range(20)]) # 20 lines sample
                except:
                    data_sample = f"File exists but sampling failed (Size: {os.path.getsize(abs_path)} bytes)"

        # Detection of format for AI guidance
        format_guidance = "LOG FORMAT: Use regex to parse lines with timestamps and component names."
        if target_path.lower().endswith('.jsonl'):
            format_guidance = "JSONL FORMAT: This is a file of JSON objects (one per line). Use `json.loads(line)` and access keys like 'outcome', 'pnl', 'entry_events' etc."
        elif target_path.lower().endswith('.db'):
            format_guidance = "SQLITE DB FORMAT: Use `sqlite3` to query the tables found in the sample."

        prompt = rf"""
[INST]
You are The Sovereign Architect (The Master Forger). 
Your task is to BUILD a brand new Sovereign Plugin from scratch.

DATA CONTEXT (Sample):
{data_sample}

DATA FORMAT GUIDANCE:
{format_guidance}

USER OBJECTIVE:
{objective}

FILE PATH INVOLVED:
{target_path}

RULES FOR FORGING:
1. Create a clean, professional Python script.
2. Unified interface: `def run_forensic(context: dict) -> dict:`. 
3. Logic: Parse/Analyze the data to fulfill the USER OBJECTIVE.
4. CRITICAL: "Sequential Analysis". The objective may require matching events across multiple lines.
5. LOG TEMPLATES (Use these patterns):
   - Judge Signal: `r'Agent\.(Judge_\w+) \| INFO \| \[.*\] ⚖️ Mandatory Direction: (BUY|SELL|HOLD)'`
   - Court Decree: `r'Court\.V2 \| INFO \| ⚪ Sovereign Decree: (WAIT|BUY|SELL)'`
6. STATE TRACKING: If matching a sequence, store the state of the last Judge Signal and compare it with the *very next* Sovereign Decree found in the log.
7. COMPATIBILITY: Ensure the returned `dict` is JSON serializable (convert `numpy` types or `int64` to standard `int/float`). Do NOT use undeclared variables like `logger`.
8. PATH HANDLING: Calculate `project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))`.
9. Tone: Sovereign.
10. OUTPUT RAW PYTHON CODE ONLY. NO MARKDOWN. NO EXPLANATIONS.
[/INST]
"""
        print(f"🧠 [OLLAMA] Designing tool logic...")
        plugin_code = await self._call_ollama(prompt)
        
        if not plugin_code or "def run_forensic" not in plugin_code:
            print("❌ Failure: AI failed to forge the tool.")
            return

        # Register it
        # Handle Arabic/Unicode in naming by filtering non-word characters but keeping letters
        clean_name = re.sub(r'[^\w\s]', '', objective[:20])
        clean_name = re.sub(r'\s+', '_', clean_name).lower()
        if not clean_name:
            clean_name = "custom"
            
        plugin_id = f"{clean_name}_{datetime.now().strftime('%M%S')}"
        plugin_filename = f"lab_plugin_{plugin_id}.py"
        plugin_path = os.path.join(PROJECT_ROOT, "src", "lab_plugins", plugin_filename)
        
        with open(plugin_path, "w", encoding="utf-8") as f:
            f.write(plugin_code)

        self.registry["plugins"][plugin_id] = {
            "name": plugin_id.upper(),
            "original_file": "GENERTED_BY_FORGE",
            "plugin_file": plugin_path,
            "registered_at": datetime.now().isoformat(),
            "version": "1.0-FORGED",
            "objective": objective
        }
        self._save_registry()
        
        print(f"✅ [SUCCESS] New Tool Forged: {plugin_id.upper()}")
        print(f"📍 Location: src/lab_plugins/{plugin_filename}")
        print(f"🚀 Usage: python scripts/Sovereign_Lab.py run {plugin_id}")

if __name__ == "__main__":
    lab = SovereignLab()
    if len(sys.argv) < 2:
        print("Usage: python scripts/Sovereign_Lab.py [web | status | consult <paths...> | ingest <path> | run <plugin_id> | find <query> | snapshot <msg> | use <plugin_id> for what? | archive [--all | id]]")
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
        elif sys.argv[1].lower() == "web":
            asyncio.run(lab.start_web_server())
        elif sys.argv[1].lower() == "consult" and len(sys.argv) > 2:
            paths = sys.argv[2:]
            asyncio.run(lab.consult_paths(paths))
        elif sys.argv[1].lower() == "forge" and len(sys.argv) > 3:
            path = sys.argv[2]
            obj = " ".join(sys.argv[3:])
            asyncio.run(lab.forge_plugin(path, obj))
        elif sys.argv[1].lower() == "find" and len(sys.argv) > 2:
            query = " ".join(sys.argv[2:])
            asyncio.run(lab.find_plugin(query))
        elif sys.argv[1].lower() == "ingest" and len(sys.argv) > 2:
            script_path = sys.argv[2]
            method = "legacy"
            if "--method" in sys.argv:
                idx = sys.argv.index("--method")
                if idx + 1 < len(sys.argv):
                    method = sys.argv[idx + 1]
            asyncio.run(lab.ingest_script(script_path, method=method))
        elif sys.argv[1].lower() == "archive":
            plugin_id = None
            if "--all" not in sys.argv and len(sys.argv) > 2:
                plugin_id = sys.argv[2]
            asyncio.run(lab.archive_original(plugin_id))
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
                arg = sys.argv[i]
                if arg.startswith("--"):
                    key = arg.lstrip("-")
                    # If it's --help, we often want to just pass it as True
                    if i + 1 < len(sys.argv) and not sys.argv[i+1].startswith("--"):
                        context[key] = sys.argv[i+1]
                        i += 2
                    else:
                        context[key] = True
                        i += 1
                else:
                    # Treat positional args after plugin_id as unknown context or skip
                    i += 1
            
            asyncio.run(lab.run_plugin(plugin_id, context))
        else:
            print("❌ Invalid command.")
