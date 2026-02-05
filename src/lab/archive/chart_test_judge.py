import asyncio
import os
import sys
import json
import pandas as pd
from datetime import datetime, timedelta
import logging

# إضافة مسار المشروع للجذر لضمان عمل الاستيرادات
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.data.data_vault import DataVault
from src.core.bus import MessageBus
from src.court.judge_loader import JudgeLoader
from src.core.agent import BaseAgent

# إعداد السجلات
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger("Sovereign.ChartTest")
logger.setLevel(logging.INFO)

# ==========================================
# 🛠️ CONFIGURATION
# ==========================================
SYMBOL = "BTCUSDT"
TIMEFRAME = "15m"
DAYS_BACK = 60
JUDGE_NAME = "Strategy_SovereignOracle" # اسم القاضي المستهدف (يجب أن يكون في src/strategies)
OUTPUT_HTML = "src/lab/judge_backtest_chart.html"

async def run_visual_simulation(judge_class_name: str, symbol: str, timeframe: str, days: int):
    print(f"\n🚀 [INIT] بدء محاكاة القاضي: {judge_class_name}...")
    
    # 1. تحميل البيانات التاريخية
    vault = DataVault(data_dir=r"D:\SovereignCanvas\arenaflows_v2_city\data\parquet_db")
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    df = vault.get_data(symbol, timeframe=timeframe, start_date=start_date, end_date=end_date)
    print(f"📊 تم تحميل {len(df)} شمعة تاريخية.")

    # 2. تهيئة القاضي (Dynamic Loading)
    bus = MessageBus()
    import importlib.util
    
    target_judge = None
    strategies_dir = r"D:\SovereignCanvas\arenaflows_v2_city\src\strategies"

    # A. محاولة البحث المباشر أولاً (بحث عن الملف الذي يحتوي الكلاس)
    print(f"🔍 جاري البحث عن ملف تعريف القاضي: {judge_class_name}...")
    found_file = None
    
    if os.path.exists(strategies_dir):
        for root, dirs, files in os.walk(strategies_dir):
            for f in files:
                if f.endswith(".py"):
                    try:
                        f_path = os.path.join(root, f)
                        with open(f_path, "r", encoding="utf-8") as script_file:
                            if f"class {judge_class_name}" in script_file.read():
                                found_file = f_path
                                break
                    except: continue
            if found_file: break
    
    if found_file:
        try:
            print(f"📂 تم العثور على الملف: {os.path.basename(found_file)}")
            # Dynamic Import
            spec = importlib.util.spec_from_file_location("dynamic_strategy", found_file)
            module = importlib.util.module_from_spec(spec)
            sys.modules["dynamic_strategy"] = module
            spec.loader.exec_module(module)
            
            if hasattr(module, judge_class_name):
                judge_class = getattr(module, judge_class_name)
                try:
                    # 1. Standard V2 (bus only)
                    target_judge = judge_class(bus) 
                except TypeError:
                    try:
                        # 2. V1 Legacy (No args)
                        target_judge = judge_class()
                        target_judge.bus = bus
                    except TypeError:
                        try:
                            # 3. Explicit Name + Bus (BaseAgent requirement sometimes)
                            target_judge = judge_class(judge_class_name, bus)
                        except Exception as e3:
                             print(f"⚠️ فشل تهيئة الكلاس (All Constructors Failed): {e3}")
                             target_judge = None

                if target_judge:
                    print(f"⚖️ تم تفعيل القاضي (تحميل ديناميكي): {judge_class_name} من الموديول {module.__file__}")
        except Exception as e:
            print(f"⚠️ فشل التحميل الديناميكي: {e}")

    # B. العودة للطريقة التقليدية إذا فشل الديناميكي
    if not target_judge:
        print("⚠️ التحميل الديناميكي لم ينجح، جاري تجربة JudgeLoader...")
        all_judges = JudgeLoader.load_judges_from_folder(strategies_dir, bus)
        for j in all_judges:
            if j.name == judge_class_name or type(j).__name__ == judge_class_name:
                target_judge = j
                break

    if not target_judge:
        print(f"❌ خطأ فادح: لم يتم العثور على القاضي {judge_class_name} بأي وسيلة!")
        return

    await target_judge.setup()

    # 3. محاكي "طي الزمان" (Time Warp Simulation)
    results = []
    chart_data = [] # لـ KlineCharts
    marks = [] # علامات التداول

    # تحويل DF إلى قائمة لسرعة المعالجة
    # ملاحظة: index هو الـ timestamp
    records = df.to_dict('records')
    timestamps = df.index.tolist()

    print("⏳ جاري معالجة الشموع وإصدار الأحكام...")
    
    # محاكاة مرور الوقت شمعة بشمعة
    for i in range(len(records)):
        # تحديث بيانات القاضي (نحاكي وصول شمعة جديدة)
        current_k = records[i]
        ts_ms = int(timestamps[i].timestamp() * 1000)
        
        # حقن البيانات في الوكيل (نستخدمappend_left لسرعة get_ohlcv)
        payload = {
            "timestamp": ts_ms,
            "open": float(current_k['open']),
            "high": float(current_k['high']),
            "low": float(current_k['low']),
            "close": float(current_k['close']),
            "volume": float(current_k['volume'])
        }
        
        # تحديث بيانات الوكيل الداخلية
        for k in target_judge.ohlcv_data:
            if k in payload:
                target_judge.ohlcv_data[k].appendleft(payload[k])
        
        # تخزين بيانات الشارت
        chart_data.append(payload)

        # استدعاء القرار (فقط بعد توفر الحد الأدنى من البيانات، مثلاً 50 شمعة)
        if i > 50:
            try:
                verdict = await target_judge.get_verdict(symbol)
                
                if verdict['direction'] != 'WAIT':
                    marks.append({
                        "timestamp": ts_ms,
                        "price": payload['close'],
                        "direction": verdict['direction'],
                        "comment": verdict['comment'],
                        "confidence": verdict.get('confidence', 0)
                    })
                    print(f"   🚩 {current_time_str(ts_ms)} | {verdict['direction']} | {verdict['comment'][:40]}...")
            except Exception as e:
                print(f"❌ ERROR in Judge: {e}")
                import traceback
                traceback.print_exc()

        if i % 100 == 0:
            print(f"   >> تمت معالجة {i}/{len(records)} شمعة...")

    print(f"\n✅ انتهت المحاكاة. تم العثور على {len(marks)} قرار.")
    
    # 4. حساب SwingMACD_v10
    print("🌊 جاري تحليل الموجات (SwingMACD_v10)...")
    from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10
    sm = SwingMACD_v10()
    
    # تحويل البيانات التاريخية لـ DF يتوافق مع المؤشر
    sdf = pd.DataFrame(chart_data)
    # المؤشر يتوقع عمود 'time'
    sdf['time'] = sdf['timestamp']
    sm_results = sm.calculate(sdf)
    
    # استخراج نقاط الـ Swing فقط للرسم
    swings = [r for r in sm_results if r['price_at_swing'] is not None]
    print(f"✅ تم اكتشاف {len(swings)} نقطة تحول (Swings).")

    # 5. توليد ملف HTML (KlineCharts)
    render_to_kline_charts(chart_data, marks, swings, judge_class_name)

def current_time_str(ms):
    return datetime.fromtimestamp(ms / 1000.0).strftime("%Y-%m-%d %H:%M")

def render_to_kline_charts(klines, marks, swings, judge_name):
    print(f"🎨 جاري رسم اللوحة السيادية: {OUTPUT_HTML}...")
    
    # علامات القرارات (الأسهم)
    graphic_marks = []
    for m in marks:
        color = "#26a69a" if m['direction'] == "BUY" else "#ef5350"
        if m['direction'] == "EXIT": color = "#FF9600"
        graphic_marks.append({
            "timestamp": m['timestamp'],
            "price": m['price'],
            "direction": m['direction'],
            "text": f"{m['direction']}: {m['comment']}",
            "color": color
        })

    # نقاط الـ Swing والخطوط بينها
    swing_data = [] # سيتم استخدامه في JS لرسم الخطوط
    for s in swings:
        swing_data.append({
            "timestamp": int(s['time']),
            "price": float(s['price_at_swing']),
            "color": s['color'],
            "type": s['swing_type']
        })

    html_template = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Judge Simulation: {judge_name}</title>
        <script src="https://cdn.jsdelivr.net/npm/klinecharts/dist/klinecharts.min.js"></script>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap" rel="stylesheet">
        <style>
            body {{ margin: 0; background-color: #0d1117; color: #c9d1d9; font-family: 'Inter', sans-serif; overflow: hidden; }}
            #chart {{ width: 100vw; height: 100vh; }}
            .header {{
                position: absolute; top: 15px; left: 60px; z-index: 100;
                background: rgba(22, 27, 34, 0.9); padding: 10px 20px; 
                border-radius: 8px; border: 1px solid #30363d;
                box-shadow: 0 4px 12px rgba(0,0,0,0.5);
            }}
            .header h1 {{ margin: 0; font-size: 18px; color: #58a6ff; }}
            .header p {{ margin: 5px 0 0; font-size: 12px; color: #8b949e; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>⚖️ {judge_name} Backtest</h1>
            <p>Symbol: {SYMBOL} | Timeframe: {TIMEFRAME} | Swings: {len(swings)} | Marks: {len(marks)}</p>
        </div>
        <div id="chart"></div>
        <script>
            const chartData = {json.dumps(klines)};
            const signalMarks = {json.dumps(graphic_marks)};
            const swingPoints = {json.dumps(swing_data)};

            const chart = klinecharts.init('chart');
            
            // Sovereign Theme
            chart.setStyles({{
                grid: {{ horizontal: {{ color: '#21262d' }}, vertical: {{ color: '#21262d' }} }},
                candle: {{
                    bar: {{ upColor: '#2ea043', downColor: '#f85149', noChangeColor: '#8b949e' }},
                    priceMark: {{ last: {{ show: true, line: {{ show: true, color: '#58a6ff' }} }} }}
                }}
            }});

            chart.applyNewData(chartData);

            chart.applyNewData(chartData);

            // 1. Draw Swings (Waves) - Direct Overlay without explicit PaneID (Defaults to Main)
            if (swingPoints.length > 1) {{
                for (let i = 0; i < swingPoints.length - 1; i++) {{
                    const s1 = swingPoints[i];
                    const s2 = swingPoints[i+1];
                    
                    chart.createOverlay({{
                        name: 'segment',
                        // paneId: removed to use default main pane
                        points: [
                            {{ timestamp: s1.timestamp, value: s1.price }},
                            {{ timestamp: s2.timestamp, value: s2.price }}
                        ],
                        styles: {{
                            line: {{
                                color: s2.color,
                                size: 3,
                                style: 'solid'
                            }}
                        }},
                        lock: true
                    }});
                }}
            }}

            // 2. Draw Decision Marks (Using simpleAnnotation Overlay)
            signalMarks.forEach((s) => {{
                chart.createOverlay({{
                    name: 'simpleAnnotation',
                    extendData: s.direction === 'BUY' ? '▲ BUY' : '▼ SELL',
                    points: [{{ timestamp: s.timestamp, value: s.price }}],
                    styles: {{
                        title: {{
                            color: '#FFFFFF',
                            size: 12,
                            family: 'Inter',
                            weight: 'bold',
                            paddingLeft: 4,
                            paddingRight: 4,
                            paddingTop: 4,
                            paddingBottom: 4,
                            borderRadius: 4,
                            backgroundColor: s.color // Background color matches signal
                        }},
                        line: {{
                            color: s.color,
                            size: 2,
                            dashedValue: [2, 2]
                        }}
                    }},
                    lock: true
                }});
            }});

            // 3. Add Indicators (After overlays to prevent pane confusion)
            chart.createIndicator('VOL', false, {{ height: 80 }});
            chart.createIndicator('MACD', false, {{ height: 80 }});
            
            console.log("✅ Sovereign Chart Rendered: " + swingPoints.length + " Swings.");

        </script>
    </body>
    </html>
    """
    
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_template)
    
    print(f"✨ تم إنشاء التقرير المرئي بنجاح: {os.path.abspath(OUTPUT_HTML)}")

import re

def get_available_strategies():
    """Extract strategy class names from the strategies directory by scanning file content."""
    strategies_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src/strategies"))
    strategies = []
    
    if os.path.exists(strategies_dir):
        for root, dirs, files in os.walk(strategies_dir):
            for f in files:
                if f.endswith(".py") and f != "__init__.py":
                    try:
                        with open(os.path.join(root, f), "r", encoding="utf-8") as file_content:
                            content = file_content.read()
                            # Find all classes starting with Strategy_
                            matches = re.findall(r"class\s+(Strategy_\w+)", content)
                            strategies.extend(matches)
                    except Exception as e:
                        continue # Skip unreadable files
    
    return sorted(list(set(strategies)))

def select_judge_interactively():
    print("\n🔍 لم يتم تحديد قاضٍ في الأمر. جاري البحث في سجلات المحكمة...")
    candidates = get_available_strategies()
    
    if not candidates:
        print("❌ لم يتم العثور على أي استراتيجيات (Classes starting with Strategy_) in src/strategies")
        return None
        
    print("\n📜 قائمة القضاة المتاحين:")
    print("="*40)
    for idx, name in enumerate(candidates):
        print(f"   [{idx+1}] 🏛️  {name}")
    print("="*40)
        
    try:
        selection = input("\n⚖️  أدخل رقم القاضي لبدء الاستجواب (أو Enter للخروج): ")
        if selection.strip().isdigit():
            idx = int(selection) - 1
            if 0 <= idx < len(candidates):
                print(f"✅ تم اختيار: {candidates[idx]}")
                return candidates[idx]
    except KeyboardInterrupt:
        pass
        
    print("\n🚫 لم يتم الاختيار أو تم إلغاء العملية.")
    sys.exit(0)

if __name__ == "__main__":
    target_judge = JUDGE_NAME # Default from config
    
    if len(sys.argv) > 1:
        target_judge = sys.argv[1]
    else:
        # Interactive Mode
        selected = select_judge_interactively()
        if selected:
            target_judge = selected
    
    asyncio.run(run_visual_simulation(target_judge, SYMBOL, TIMEFRAME, DAYS_BACK))
