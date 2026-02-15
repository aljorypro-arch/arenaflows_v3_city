import sys
import os

# 🛡️ SOVEREIGN PATH DISCOVERY
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import asyncio
import json
import logging
import httpx
import subprocess
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Body
from src.core.bus import MessageBus
from fastapi.staticfiles import StaticFiles
from typing import List

logger = logging.getLogger("ArenaFlows.WebServer")

app = FastAPI(title="ArenaFlows Sovereign Canvas Server")

@app.get("/health")
async def health_check():
    return {"status": "sovereign_alive", "version": "V3"}

# قائمة العملاء المتصلين عبر WebSocket
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"🔗 عميل جديد متصل. الإجمالي: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"🔌 انفصال عميل. المتبقي: {len(self.active_connections)}")

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"❌ خطأ أثناء البث: {e}")

manager = ConnectionManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            logger.debug(f"📩 رسالة مستلمة من الواجهة: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"❌ خطأ في WebSocket: {e}")
        manager.disconnect(websocket)

async def broadcast_event(event_dict: dict):
    def datetime_handler(obj):
        if hasattr(obj, 'isoformat'):
            return obj.isoformat()
        return str(obj)

    try:
        data = json.dumps(event_dict, default=datetime_handler)
        await manager.broadcast(data)
    except Exception as e:
        logger.error(f"❌ فشل تحويل الحدث لـ JSON: {e}")

# --- مسارات المصنع السيادي ---

from src.agents.architect_agent import ArchitectAgent

# تهيئة المعماري للخادم
server_bus = MessageBus()
architect = ArchitectAgent("ForgeArchitect", server_bus)

@app.post("/forge/chat")
async def forge_chat(payload: dict = Body(...)):
    prompt = payload.get("prompt")
    try:
        # استخدام المعماري الموحد بدلاً من الاتصال المباشر
        # هذا يضمن استخدام "الكتاب المقدس" ونفس المنطق في كل النظام
        reply_text = await architect.ask_architect(prompt, name="ForgeQuery")
        
        if not reply_text:
            reply_text = "⚠️ لم أتمكن من استلهام رد. تأكد من تشغيل Ollama."
            
        return {"reply": f"**[رد المعماري الموحد]**\n\n{reply_text}", "suggested_code": None}
            
    except Exception as e:
        logger.error(f"❌ خطأ في المعماري: {e}")
        return {"reply": f"⚠️ العقل المعماري واجه مشكلة: {str(e)}", "suggested_code": None}

@app.post("/forge/audit")
async def forge_audit(payload: dict = Body(...)):
    code = payload.get("code", "")
    forbidden_terms = ["os.remove", "shutil.rmtree", "open('/etc/", "subprocess", "rm -rf"]
    for term in forbidden_terms:
        if term in code:
            return {"safe": False, "reason": f"تم رصد محاولة وصول محظورة: {term}"}
    return {"safe": True}

@app.post("/forge/save")
async def forge_save(payload: dict = Body(...)):
    import re
    import traceback
    import sys
    
    # ضمان إمكانية الوصول لمجلدات النظام عبر مسارات مطلقة
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    if base_dir not in sys.path:
        sys.path.append(base_dir)
        
    try:
        from src.compiler.transpiler import ArenascriptTranspiler
    except ImportError as e:
        logger.error(f"❌ فشل استيراد المترجم من {base_dir}: {e}")
        return {"status": "error", "message": f"خطأ نظام (نقص ملفات): {e}"}
    
    code = payload.get("code", "")
    
    # استخراج اسم الاستراتيجية (المنهج المعتمد في compile_strategies.py)
    strat_match = re.search(r"Strategy\s+['\"]?(\w+)['\"]?", code)
    if strat_match:
        strategy_name = strat_match.group(1)
        # حفظ الـ .arena والـ .py في نفس المجلد (src/strategies) كما يفضل compile_strategies.py
        strat_dir = os.path.join(base_dir, "src", "strategies")
        arena_path = os.path.join(strat_dir, f"{strategy_name}.arena")
        py_path = os.path.join(strat_dir, f"{strategy_name}.py")
        
        try:
            os.makedirs(strat_dir, exist_ok=True)
            
            # 1. حفظ المصدر
            with open(arena_path, "w", encoding="utf-8") as f:
                f.write(code)
            
            # 2. التحويل (Transpilation)
            transpiler = ArenascriptTranspiler()
            python_code = transpiler.transpile(strategy_name, code)
            
            # 3. حفظ الناتج
            with open(py_path, "w", encoding="utf-8") as f:
                f.write(python_code)
            
            logger.info(f"💎 تم الصهر بنجاح: {strategy_name}")
            return {"status": "success", "saved_at": arena_path, "ready": True}
            
        except Exception as e:
            error_trace = traceback.format_exc()
            logger.error(f"❌ فشل الصهر والتحويل لـ {strategy_name}:\n{error_trace}")
            return {"status": "error", "message": f"خطأ صهر فني: {str(e)}"}
    else:
        # حفظ وكلاء بايثون التقليديين
        filename = payload.get("filename", "new_agent_auto.py")
        if not filename.endswith(".py"): filename += ".py"
        path = os.path.join(base_dir, "src", "agents", filename)
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(code)
            return {"status": "success", "saved_at": path, "ready": True}
        except Exception as e:
            return {"status": "error", "message": f"خطأ حفظ: {str(e)}"}
        # حفظ عادي لملف بايثون إذا لم تكن ArenaScript
        filename = payload.get("filename", "new_agent_auto.py")
        if not filename.endswith(".py"): filename += ".py"
        path = os.path.join("src", "agents", filename)
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(code)
            return {"status": "success", "saved_at": path, "ready": True}
        except Exception as e:
            return {"status": "error", "message": str(e)}

@app.post("/api/sovereign/zero_state")
async def sovereign_zero_state():
    """تطهير كامل للنظام (Zero-State Protocol)"""
    print("🧹 [WEB_API] Invoking SOVEREIGN ZERO-STATE Protocol...")
    
    # 1. Logs
    logs_to_clear = [
        os.path.join(PROJECT_ROOT, "logs", "reign_flashback_bull_run_canvas_export.log"),
        os.path.join(PROJECT_ROOT, "logs", "flashback_cognition.log"),
        os.path.join(PROJECT_ROOT, "logs", "flashback_trades.log"),
        os.path.join(PROJECT_ROOT, "logs", "court.log")
    ]
    
    # 2. Database & Data
    files_to_purge = [
        os.path.join(PROJECT_ROOT, "data", "court_flashback", "audit_bull_run_canvas.db"),
        os.path.join(PROJECT_ROOT, "data", "karma_ledger_bull_run_canvas.json")
    ]
    
    purged = []
    for f in logs_to_clear + files_to_purge:
        if os.path.exists(f):
            try:
                os.remove(f)
                purged.append(os.path.basename(f))
            except Exception as e:
                print(f"⚠️ Failed to purge {f}: {e}")

    return {"status": "success", "purged_files": purged, "message": "System Zeroed"}

@app.post("/api/sovereign/run_flashback")
async def run_flashback():
    """تشغيل المحاكاة الكبرى (Bull Run Canvas Export) من الـ UI"""
    print("🚀 [WEB_API] Launching Bull Run Flashback Simulation...")
    script_path = os.path.join(PROJECT_ROOT, "scripts", "reign_flashback_bull_run_canvas_export.py")
    
    # تحسين التشغيل لتجنب انسداد الأنابيب (Pipe Deadlock) وضمان الاستقرار على ويندوز
    try:
        # توجيه المخرجات إلى ملف لوج منفصل بدلاً من الـ PIPEs
        log_out = open(os.path.join(PROJECT_ROOT, "logs", "flashback_execution.log"), "w", encoding="utf-8")
        
        # استخدام subprocess.Popen بشكل منفصل (Detached)
        process = subprocess.Popen(
            [sys.executable, script_path], 
            stdout=log_out, 
            stderr=subprocess.STDOUT, # دمج الخطأ مع المخرجات
            cwd=PROJECT_ROOT,
            creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0
        )
        return {"status": "launched", "pid": process.pid, "message": "Flashback in progress (New Console)"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/weightandmizen")
async def get_weight_and_mizen_data():
    """جلب سجل القضايا والأوزان للتايم لاين."""
    COURT_DIR = os.path.join(PROJECT_ROOT, "data", "court_live")
    if not os.path.exists(COURT_DIR):
        COURT_DIR = os.path.join(PROJECT_ROOT, "data", "court")
        
    try:
        cases = []
        if os.path.exists(COURT_DIR):
            case_files = sorted([f for f in os.listdir(COURT_DIR) if f.startswith("court_legacy_")])
            if case_files:
                with open(os.path.join(COURT_DIR, case_files[-1]), "r", encoding="utf-8") as f:
                    cases = json.load(f).get("cases", [])
                    
            weight_files = sorted([f for f in os.listdir(COURT_DIR) if f.startswith("weights_timeline_")])
            weights = []
            if weight_files:
                with open(os.path.join(COURT_DIR, weight_files[-1]), "r", encoding="utf-8") as f:
                    weights = json.load(f).get("history", [])
            
            return {"cases": cases, "weights": weights}
        return {"cases": [], "weights": []}
    except Exception as e:
        logger.error(f"❌ خطأ في جلب بيانات الميزان: {e}")
        return {"cases": [], "weights": []}

# --- وظائف التشغيل ---

# تحديد مسار الواجهة بشكل مطلق ومستقل عن CWD
STATIC_PATH = os.path.join(PROJECT_ROOT, "admin", "canvas")

# ربط الملفات الثابتة في النطاق العام لضمان عملها مع uvicorn و TestClient
if os.path.exists(STATIC_PATH):
    app.mount("/", StaticFiles(directory=STATIC_PATH, html=True), name="static")
    logger.info(f"📁 تم ربط واجهة الساحة السيادية من: {STATIC_PATH}")
else:
    logger.error(f"❌ لم يتم العثور على مجلد الواجهة في: {STATIC_PATH}")

async def start_server_async(host: str = "0.0.0.0", port: int = 8000):
    from uvicorn import Config, Server
    
    # تعطيل الـ reload لضمان استقرار السيرفر أثناء توليد الملفات في المحاكاة
    config = Config(app=app, host=host, port=port, log_level="info", reload=False)
    server = Server(config)
    
    logger.info(f"🚀 تشغيل سيرفر الساحة المتزامن على http://localhost:{port}")
    await server.serve()

def start_server(host: str = "127.0.0.1", port: int = 8000):
    import uvicorn
    uvicorn.run(app, host=host, port=port, log_level="info", reload=False)

if __name__ == "__main__":
    import uvicorn
    # تعطيل الـ reload المباشر لتجنب الانهيار عند حدوث تغييرات في سجلات المحاكاة
    uvicorn.run("src.core.web_server:app", host="0.0.0.0", port=8000, reload=False)
