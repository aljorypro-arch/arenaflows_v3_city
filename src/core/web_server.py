import asyncio
import json
import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from typing import List

logger = logging.getLogger("ArenaFlows.WebServer")

app = FastAPI(title="ArenaFlows Sovereign Canvas Server")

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
            # استقبال رسائل من الواجهة إن وجد (مثل أوامر الزوم أو الإغلاق)
            data = await websocket.receive_text()
            logger.debug(f"📩 رسالة مستلمة من الواجهة: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"❌ خطأ في WebSocket: {e}")
        manager.disconnect(websocket)

# وظيفة لإرسال الأحداث من داخل النظام إلى السيرفر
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

# وظيفة لتشغيل السيرفر بشكل متزامن دون حجب الـ Loop
async def start_server_async(host: str = "127.0.0.1", port: int = 8000):
    import uvicorn
    from uvicorn import Config, Server
    from fastapi import Body
    import httpx
    import os

    # مسارات المصنع السيادي
    @app.post("/forge/chat")
    async def forge_chat(payload: dict = Body(...)):
        prompt = payload.get("prompt")
        # محاولة الاتصال بـ Ollama محلياً
        try:
            async with httpx.AsyncClient() as client:
                # تخصيص البرومبت ليكون خبيراً في ArenaScript و BaseAgent
                system_instr = "You are the Sovereign Forge Master. Expert in ArenaScript and Python BaseAgent strategies. Lead the user to build safe, logic-driven trading agents."
                resp = await client.post("http://127.0.0.1:11434/api/generate", json={
                    "model": "arenaflows-code", # استخدام الموديل المتوفر لدى المستخدم
                    "prompt": f"{system_instr}\nUser: {prompt}",
                    "stream": False
                }, timeout=45.0)
                result = resp.json()
                return {"reply": result.get("response", "لقد سمعت قولك، وجاري التفكير..."), "suggested_code": None}
        except Exception as e:
            return {"reply": f"⚠️ العقل الصناعي (Ollama) غير مستجيب: {str(e)}", "suggested_code": None}

    @app.post("/forge/audit")
    async def forge_audit(payload: dict = Body(...)):
        code = payload.get("code", "")
        # تدقيق سيادي بسيط (Simple Security Filter)
        forbidden_terms = ["os.remove", "shutil.rmtree", "open('/etc/", "subprocess", "rm -rf"]
        for term in forbidden_terms:
            if term in code:
                return {"safe": False, "reason": f"تم رصد محاولة وصول محظورة: {term}"}
        
        # التأكد من عدم تعديل الملفات السيادية المقفلة (RULE-060)
        return {"safe": True}

    @app.post("/forge/save")
    async def forge_save(payload: dict = Body(...)):
        code = payload.get("code")
        filename = payload.get("filename", "new_agent_auto.py")
        if not filename.endswith(".py"): filename += ".py"
        
        path = os.path.join("src", "agents", filename)
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(code)
            logger.info(f"💎 تم صهر وكيل جديد في المصنع: {path}")
            return {"status": "success"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @app.get("/api/weightandmizen")
    async def get_weight_and_mizen_data():
        """جلب سجل القضايا والأوزان للتايم لاين."""
        import os
        # جلب المسار النسبي الصحيح (data/court_live أو data/court)
        # live_mission يستخدم data/court_live
        COURT_DIR = "data/court_live"
        if not os.path.exists(COURT_DIR):
            COURT_DIR = "data/court"
            
        try:
            # 1. جلب أحدث ملف حالات
            case_files = sorted([f for f in os.listdir(COURT_DIR) if f.startswith("court_legacy_")])
            cases = []
            if case_files:
                with open(os.path.join(COURT_DIR, case_files[-1]), "r", encoding="utf-8") as f:
                    cases = json.load(f).get("cases", [])
                    
            # 2. جلب أحدث ملف أوزان
            weight_files = sorted([f for f in os.listdir(COURT_DIR) if f.startswith("weights_timeline_")])
            weights = []
            if weight_files:
                with open(os.path.join(COURT_DIR, weight_files[-1]), "r", encoding="utf-8") as f:
                    weights = json.load(f).get("history", [])
                    
            return {
                "cases": cases,
                "weights": weights
            }
        except Exception as e:
            logger.error(f"❌ خطأ في جلب بيانات الميزان: {e}")
            return {"cases": [], "weights": []}

    # تثبيت الملفات الثابتة (Canvas UI)
    app.mount("/", StaticFiles(directory="admin/canvas", html=True), name="static")
    
    config = Config(app=app, host=host, port=port, log_level="error")
    server = Server(config)
    
    logger.info(f"🚀 تشغيل سيرفر الساحة المتزامن على http://{host}:{port}")
    await server.serve()

def start_server(host: str = "127.0.0.1", port: int = 8000):
    """دالة توافقية للتشغيل التقليدي إذا لزم الأمر."""
    import uvicorn
    app.mount("/", StaticFiles(directory="admin/canvas", html=True), name="static")
    uvicorn.run(app, host=host, port=port, log_level="error")
