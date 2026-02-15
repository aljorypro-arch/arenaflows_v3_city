import os
import sys
import json
import pandas as pd
import asyncio
import importlib
import pandas_ta as ta  # Fix: Enable pandas_ta extension


# إضافة مسار المشروع الأساسي للـ PYTHONPATH
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(ROOT_DIR)

import subprocess
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import List, Dict, Any
import subprocess
from src.core.bus import MessageBus
from src.data.data_vault import DataVault

app = FastAPI(title="Sovereign Canvas - ArenaFlows")

# إعداد المسارات المطلقة
DATA_DIR = os.path.join(ROOT_DIR, "data", "parquet_db")
STRATEGY_DIR = os.path.join(ROOT_DIR, "src", "agents")
STATIC_DIR = os.path.join(ROOT_DIR, "src", "web", "static")
TEMPLATES_DIR = os.path.join(ROOT_DIR, "src", "web", "templates")

os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(TEMPLATES_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Mount pro-repo to serve assets directly if needed
PRO_REPO_DIR = os.path.join(ROOT_DIR, "src", "web", "pro-repo")
if os.path.exists(PRO_REPO_DIR):
    app.mount("/pro-repo", StaticFiles(directory=PRO_REPO_DIR), name="pro-repo")

templates = Jinja2Templates(directory=TEMPLATES_DIR)

# تهيئة خزينة البيانات
vault = DataVault(data_dir=DATA_DIR)
print(f"📡 [DATA_VAULT]: Initialized at {DATA_DIR}")

@app.get("/", response_class=HTMLResponse)
async def get_index(request: Request):
    # الحصول على الرموز المتاحة من الخزينة
    symbols = vault.get_available_symbols()
    
    # الحصول على جميع الأطر الزمنية المدعومة (سواء كانت موجودة كملفات أو يمكن تجميعها)
    timeframes = list(vault.TIMEFRAME_MAP.keys())
    
    strategies = []
    if os.path.exists(STRATEGY_DIR):
        files = [f for f in os.listdir(STRATEGY_DIR) if f.startswith("strategy_") and f.endswith(".py")]
        strategies = [f.replace("strategy_", "").replace(".py", "") for f in files]
        blacklist = ["base", "economic", "legacy"]
        strategies = [s for s in strategies if s.lower() not in blacklist]

    return templates.TemplateResponse("index.html", {
        "request": request,
        "symbols": sorted(symbols),
        "timeframes": timeframes, # ترتيب محدد في DataVault
        "strategies": sorted(strategies)
    })

@app.get("/canvas-pro", response_class=HTMLResponse)
async def get_canvas_pro(request: Request):
    return templates.TemplateResponse("canvas_pro.html", {"request": request})

@app.get("/api/data/{symbol}/{timeframe}")
async def get_ohlcv(symbol: str, timeframe: str):
    print(f"🔍 [REQUEST]: {symbol} @ {timeframe}")
    
    try:
        # استخدام الخزينة لجلب البيانات (تقوم بالتجميع التلقائي)
        df = vault.get_data(symbol, timeframe=timeframe)
        
        chart_data = []
        for ts, row in df.iterrows():
            # تحويل timestamp إلى ms
            if isinstance(ts, pd.Timestamp):
                ts_val = int(ts.timestamp() * 1000)
            else:
                ts_val = int(ts)
                if ts_val < 10000000000: ts_val *= 1000
            
            chart_data.append({
                "timestamp": ts_val,
                "open": float(row['open']),
                "high": float(row['high']),
                "low": float(row['low']),
                "close": float(row['close']),
                "volume": float(row['volume'])
            })
        
        print(f"✅ [DATA LOADED]: {len(chart_data)} candles (Resampled to {timeframe})")
        return chart_data
        
    except Exception as e:
        print(f"❌ [DATA ERROR]: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/inspect")
async def inspect_snapshot(data: Dict[str, Any]):
    symbol = data.get("symbol")
    timeframe = data.get("timeframe")
    strategy_name = data.get("strategy")
    target_idx = data.get("index") 
    
    try:
        # استخدام الخزينة للجلب والتجميع
        full_df = vault.get_data(symbol, timeframe=timeframe)
        
        if target_idx is None or target_idx >= len(full_df):
            target_idx = len(full_df) - 1
            
        start_idx = max(0, target_idx - 199)
        slice_df = full_df.iloc[start_idx : target_idx + 1]
    
        module_path = f"src.agents.strategy_{strategy_name.lower()}"
        module = importlib.import_module(module_path)
        class_name = None
        for item in dir(module):
            if item.lower() == f"strategy_{strategy_name.lower()}":
                class_name = item
                break
        
        if not class_name:
            raise Exception(f"Could not find strategy class for {strategy_name}")
            
        agent_class = getattr(module, class_name)
        
        # إنشاء متغير لالتقاط النية مباشرة
        captured_intent = {"action": "WAIT", "basis": "No intent emitted", "confidence": 0}
        
        # حقن دالة emit_intent مخصصة تلتقط النية مباشرة
        original_emit_intent = agent_class.emit_intent
        async def custom_emit_intent(self, details):
            nonlocal captured_intent
            print(f"🔍 [CUSTOM_EMIT] Capturing intent: {details}")
            captured_intent = details
            print(f"🔍 [CUSTOM_EMIT] Intent captured successfully")
        
        # إنشاء الوكيل
        bus = MessageBus()
        agent = agent_class(strategy_name, bus)
        agent.emit_intent = lambda details: custom_emit_intent(agent, details)
        
        print(f"🔍 [AGENT CREATED]: {strategy_name}, simulation_mode={agent.simulation_mode}")
        
        agent.simulation_mode = False
        
        # محاكاة مرور البيانات
        for ts, row in slice_df.iterrows(): 
            if isinstance(ts, pd.Timestamp):
                ts_val = int(ts.timestamp())
            else:
                ts_val = int(ts)

            p = {
                "open": row["open"],
                "high": row["high"],
                "low": row["low"],
                "close": row["close"],
                "volume": row["volume"],
                "timestamp": ts_val
            }
            class MockEvent: 
                def __init__(self, p): self.payload = p
            await agent.on_market_ohlcv_sync(MockEvent(p))
        
        print(f"🧠 [CALLING on_tick]...")
        await agent.on_tick(None)
        print(f"✅ [on_tick COMPLETED]")
        
        # إعطاء فرصة للحدث ليُعالج
        await asyncio.sleep(0.1)
        print(f"🔍 [CAPTURED INTENT]: {captured_intent}")
        
        return {
            "status": "success",
            "decision": captured_intent,
            "timestamp": int(slice_df.index[-1].timestamp()) if isinstance(slice_df.index[-1], pd.Timestamp) else int(slice_df.index[-1])
        }

    except Exception as e:
        import traceback
        print(f"❌ [INSPECT ERROR]: {str(e)}")
        traceback.print_exc()
        return {"status": "error", "message": f"{str(e)}\n{traceback.format_exc()}"}

@app.post("/api/scan")
async def scan_strategy(data: Dict[str, Any]):
    """
     endpoint سريع لفحص الشارت بالكامل وتحديد نقاط الدخول والخروج التي تقترحها الاستراتيجية
    """
    symbol = data.get("symbol")
    timeframe = data.get("timeframe")
    strategy_name = data.get("strategy")
    
    try:
        # 1. تحميل وتجهيز البيانات
        full_df = vault.get_data(symbol, timeframe=timeframe)
        
        # 2. ⚡ استخدام آلة الزمن (Vector Engine) للفحص الفائق السرعة
        from src.simulator.vector_engine import VectorEngine
        
        print(f"🚀 [SCANNER] Starting Time Machine Scan for {symbol} ({len(full_df)} candles)...")
        
        engine = VectorEngine(full_df)
        signals = engine.run_strategy(strategy_name)
        
        print(f"✅ [SCANNER] Time Machine Complete: Found {len(signals)} signals.")
        
        return {
            "status": "success",
            "signals": signals
        }
        
    except Exception as e:
        import traceback
        print(f"❌ [SCAN ERROR]: {str(e)}")
        traceback.print_exc()
        return {"status": "error", "message": str(e)}

@app.get("/api/sovereign/monitor")
async def get_sovereign_monitor():
    """جلب بيانات المراقبة الحية من ملف monitor.json"""
    monitor_path = os.path.join(ROOT_DIR, "src", "lab", "monitor.json")
    if not os.path.exists(monitor_path):
        return {"status": "waiting", "message": "Simulation not started"}
    
    try:
        with open(monitor_path, "r") as f:
            data = json.load(f)
        
        # إضافة العملة النشطة الحالية للبيانات ليعرف الـ UI ما تم اختياره
        sym_file = os.path.join(ROOT_DIR, "data", "active_symbol.json")
        active_sym = "BTCUSDT"
        if os.path.exists(sym_file):
            with open(sym_file, "r") as f:
                active_sym = json.load(f).get("active_symbol", "BTCUSDT")
        
        data["active_symbol"] = active_sym
        
        # جلب بيانات "البداية السيادية" (Genesis Data)
        db_path = os.path.join(ROOT_DIR, "data", "court_live", "sovereign_court.db")
        if os.path.exists(db_path):
            import sqlite3
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT timestamp, (SELECT entry_price FROM votes WHERE session_id = s.id LIMIT 1) as price FROM sessions s ORDER BY timestamp ASC LIMIT 1")
            genesis = cursor.fetchone()
            if genesis:
                data["genesis"] = {
                    "timestamp": genesis[0], # إرسال الـ raw string (2026-02-10T...)
                    "price": float(genesis[1]) if genesis[1] else 0
                }
            conn.close()

        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sovereign/select_symbol/{symbol}")
async def select_sovereign_symbol(symbol: str):
    """تغيير العملة النشطة التي يراقبها النظام"""
    sym_file = os.path.join(ROOT_DIR, "data", "active_symbol.json")
    try:
        os.makedirs(os.path.dirname(sym_file), exist_ok=True)
        with open(sym_file, "w") as f:
            json.dump({"active_symbol": symbol}, f)
        print(f"🔄 [SYMBOL_SHIFT]: Active monitor changed to {symbol}")
        return {"status": "success", "active_symbol": symbol}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sovereign/decisions/{symbol}")
async def get_sovereign_decisions(symbol: str):
    """جلب قرارات المحكمة بصيغة قابلة للرسم على الشارت"""
    db_path = os.path.join(ROOT_DIR, "data", "court_live", "sovereign_court.db")
    if not os.path.exists(db_path):
        return {"status": "error", "message": "Database not found"}
    
    try:
        import sqlite3
        conn = sqlite3.connect(db_path)
        # جلب الجلسات مع متوسط سعر الدخول المقترح من القضاة
        query = """
        SELECT s.timestamp, s.final_action, s.final_score, AVG(v.entry_price) as avg_price
        FROM sessions s
        JOIN votes v ON s.id = v.session_id
        WHERE s.symbol = ?
        GROUP BY s.id
        ORDER BY s.timestamp DESC
        LIMIT 100
        """
        db_df = pd.read_sql_query(query, conn, params=(symbol,))
        conn.close()
        
        if db_df.empty:
            return {"status": "success", "decisions": []}

        # جلب بيانات السوق للمطابقة (نأخذ آخر 1000 شمعة)
        market_df = vault.get_data(symbol, timeframe="15m") # نفترض 15د كمقياس افتراضي للقرار
        
        decisions = []
        for _, row in db_df.iterrows():
            action = row['final_action']
            if action == 'WAIT': continue 
            
            # تحويل التوقيت إلى Timestamp للبحث
            dt = pd.to_datetime(row['timestamp'])
            ts_val = int(dt.timestamp() * 1000)
            
            # محاولة جلب السعر من بيانات السوق إذا كان 0 في الداتا بيز
            price = row['avg_price']
            if price <= 0 and not market_df.empty:
                # البحث عن أقرب توقيت في بيانات السوق
                # نقوم بتقريب التوقيت لأقرب شمعة 15 دقيقة سابقة
                target_ts = dt.floor('15T')
                if target_ts in market_df.index:
                    price = market_df.loc[target_ts, 'close']
                else:
                    # إذا لم نجد الشمعة بالضبط، نأخذ السعر الذي يسبق هذا التوقيت مباشرة
                    past_data = market_df[market_df.index <= dt]
                    if not past_data.empty:
                        price = past_data.iloc[-1]['close']

            if price is not None and price > 0:
                decisions.append({
                    "timestamp": ts_val,
                    "action": action, # BUY/SELL/EXIT
                    "price": float(price),
                    "score": row['final_score']
                })
            
        return {"status": "success", "decisions": decisions}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sovereign/archive")
async def get_sovereign_archive():
    """جلب سجلات المحكمة من قاعدة البيانات"""
    db_path = os.path.join(ROOT_DIR, "data", "court_live", "sovereign_court.db")
    if not os.path.exists(db_path):
        return {"status": "error", "message": "Database not found"}
    
    try:
        import sqlite3
        conn = sqlite3.connect(db_path)
        sessions_df = pd.read_sql_query("SELECT * FROM sessions ORDER BY id DESC LIMIT 50", conn)
        conn.close()
        return sessions_df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sovereign/waves/{symbol}/{timeframe}")
async def get_sovereign_waves(symbol: str, timeframe: str):
    """جلب بيانات الموجات (SwingMACD Vector) للشارت المحترف"""
    try:
        # 1. جلب البيانات من الخزينة
        df = vault.get_data(symbol, timeframe=timeframe)
        if df.empty:
            return {"status": "error", "message": "No data found"}

        # 2. استدعاء محرك الموجات السيادي (النسخة النخبوية - Ultimate)
        lib_path = os.path.join(ROOT_DIR, 'src/libraries/indicators/swingmacd')
        if lib_path not in sys.path:
            sys.path.append(lib_path)
        
        from swingmacd_sovereign import SwingMACD_Sovereign
        
        sm = SwingMACD_Sovereign()
        # المحرك يقبل DF ويعيد قائمة قواميس (Records) بشكل افتراضي
        results = sm.calculate(df)
        
        # 3. استخراج الموجات وتجهيزها للـ HTML بطريقة مقاومة للأخطاء
        raw_swings = []
        
        # نأخذ آخر 100 سوينغ فقط لضمان الأداء والتركيز
        results_slice = results[-100:] if len(results) > 100 else results
        
        for r in results_slice:
            s_type_raw = r.get('swing_type')
            s_price = r.get('price_at_swing')
            
            if s_type_raw and s_price is not None and not pd.isna(s_price):
                ts = r.get('time') or r.get('timestamp') or r.get('index')
                if ts is None: continue 
                try:
                    ts_val = int(pd.to_datetime(ts).timestamp() * 1000)
                except: continue
                
                s_type = "HIGH" if "High" in str(s_type_raw) else "LOW"
                raw_swings.append({
                    "timestamp": ts_val,
                    "price": float(s_price),
                    "type": s_type
                })

        # 4. تطبيق الترقيم العكسي السيادي (0-5 لأحدث 6 نقاط)
        formatted_swings = []
        n_swings = len(raw_swings)
        
        for i, s in enumerate(raw_swings):
            # إذا كانت النقطة ضمن آخر 6 نقاط
            if i >= n_swings - 6:
                label = str(i - (n_swings - 6))
            else:
                label = f"P{i}"
                
            s["label"] = label
            s["color"] = "#39ff14" if s["type"] == "HIGH" else "#ff3131"
            formatted_swings.append(s)
            
        return {
            "status": "success",
            "symbol": symbol,
            "timeframe": timeframe,
            "engine": "SOVEREIGN_ULTIMATE",
            "swings": formatted_swings
        }
    except Exception as e:
        import traceback
        print(f"❌ [WAVES_VECTOR ERROR]: {str(e)}")
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

if __name__ == "__main__":
    import uvicorn
    # تم تفعيل الـ reload التلقائي لتسهيل التطوير البرمجي السيادي
    uvicorn.run("main:app", host="0.0.0.0", port=8015, reload=True)
