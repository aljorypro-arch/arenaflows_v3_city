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

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import List, Dict, Any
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8015)
