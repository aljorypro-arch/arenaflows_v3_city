import json
import os
import sys

# Paths
current_dir = os.path.dirname(os.path.abspath(__file__))
# Data is now in the SAME directory
json_path = os.path.join(current_dir, "battle_data_dump.json")
trades_path = os.path.join(current_dir, "battle_trades_dump.json")
output_html = os.path.join(current_dir, "battle_dump_chart.html")

print(f"📂 Reading Data: {json_path}")

try:
    with open(json_path, 'r') as f:
        raw_klines = json.load(f)
except FileNotFoundError:
    print("❌ Error: battle_data_dump.json not found!")
    sys.exit(1)

# Transform Data for KlineCharts
chart_data = []
for k in raw_klines:
    chart_data.append({
        "timestamp": k[0],
        "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5])
    })

print(f"📊 Processing {len(chart_data)} candles...")

# Read Trades if available
# Read Trades if available
from datetime import datetime
trades_data = []
if os.path.exists(trades_path):
    print(f"📂 Reading Trades: {trades_path}")
    with open(trades_path, 'r') as f:
        raw_trades = json.load(f)
        for t in raw_trades:
            try:
                # 1. Create ENTRY Event
                dt_entry = datetime.strptime(t['entry_time'], "%Y-%m-%d %H:%M")
                ts_entry = int(dt_entry.timestamp() * 1000)
                
                entry_event = {
                    "type": "ENTRY",
                    "direction": t['direction'], # BUY or SHORT
                    "timestamp": ts_entry,
                    "price": 0, # Will be filled by kline map
                    "pnl": 0 # Entry has no PnL
                }
                trades_data.append(entry_event)

                # 2. Create EXIT Event (if exit_time exists)
                if t.get('exit_time') and t['exit_time'] != "OPEN":
                     dt_exit = datetime.strptime(t['exit_time'], "%Y-%m-%d %H:%M")
                     ts_exit = int(dt_exit.timestamp() * 1000)
                     
                     exit_event = {
                        "type": "EXIT",
                        "direction": "EXIT",
                        "timestamp": ts_exit,
                        "price": 0, 
                        "pnl": t['pnl'] # Exit carries the PnL
                     }
                     trades_data.append(exit_event)

            except Exception as e:
                print(f"Skipping trade {t}: {e}")

# Map prices from chart data for visualization
# Create a map for fast lookup
kline_map = {x['timestamp']: x['close'] for x in chart_data}
for t in trades_data:
    if t['timestamp'] in kline_map:
        t['price'] = kline_map[t['timestamp']]
    else:
        t['price'] = chart_data[0]['close'] 

# Smart Indicator Detection
strategy_name = "SovereignRubberBand_v2"
if trades_data:
    # Try to get the actual judge name from trades
    strategy_name = trades_data[0].get('judge', strategy_name)

indicators_to_show = []
# Map pandas_ta calls to KlineCharts codes
TA_MAP = {
    'bbands': 'BOLL',
    'rsi': 'RSI',
    'macd': 'MACD',
    'adx': 'ADX',
    'ema': 'EMA',
    'sma': 'MA',
    'atr': 'ATR',
    'vol': 'VOL'
}

# Correct Path Calculation: current_dir is src/lab/forge/battle
# We want src/strategies
src_dir = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
strategy_file = os.path.join(src_dir, "strategies", f"{strategy_name}.py")

# Resilient Filename Matching
if not os.path.exists(strategy_file) and strategy_name.startswith("Strategy_"):
    base_name = strategy_name.replace("Strategy_", "")
    alt_file = os.path.join(src_dir, "strategies", f"{base_name}.py")
    if os.path.exists(alt_file):
        strategy_file = alt_file

print(f"🔍 Analyzing Strategy: {strategy_name} ({strategy_file})")
if os.path.exists(strategy_file):
    with open(strategy_file, 'r', encoding='utf-8') as f:
        content = f.read().lower()
        for ta_func, kc_code in TA_MAP.items():
            if f"ta.{ta_func}" in content:
                # Avoid duplicates
                if kc_code not in indicators_to_show:
                    indicators_to_show.append(kc_code)

if not indicators_to_show:
    indicators_to_show = ['VOL', 'MACD'] # Defaults
print(f"✨ Detected Indicators: {indicators_to_show}")

# --- SwingMACD Calculation ---
# Add SwingMACD to indicators to ensure MACD sub-pane exists for context
if 'MACD' not in indicators_to_show:
    indicators_to_show.append('MACD')

import pandas as pd
# Correct Path Calculation: We need the root of the project (arenaflows_v2_city) 
# current_dir is src/lab/forge/battle (4 levels deep)
repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_dir))))
if repo_root not in sys.path:
    sys.path.append(repo_root)

from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10

print("🌊 Calculating SwingMACD Zig-Zag...")
swing_points = []
try:
    df_klines = pd.DataFrame(chart_data)
    # SwingMACD needs column names: timestamp (NOT time)
    # df_klines.rename(columns={'timestamp': 'time'}, inplace=True) # REMOVED: Caused KeyError
    
    sm = SwingMACD_v10()
    results = sm.calculate(df_klines)
    
    for r in results:
        if r['swing_type']:
            swing_points.append({
                "timestamp": r['timestamp'],
                "price": r['price_at_swing'],
                "type": r['swing_type']
            })
except Exception as e:
    print(f"⚠️ SwingMACD Error: {e}")

swing_json = swing_points
print(f"✅ Found {len(swing_json)} momentum swings.")

# --- 🔨 Hammer Detection Logic ---
hammers = []
for candle in chart_data:
    # Safely get OHLC
    # Note: chart_data keys: timestamp, open, high, low, close, volume
    open_ = candle['open']
    close = candle['close']
    high = candle['high']
    low = candle['low']

    # Formula from SovereignRubberBand_v3.py
    body = abs(close - open_)
    upper_wick = high - max(close, open_)
    lower_wick = min(close, open_) - low

    # Bullish Hammer: Long lower wick, small body
    is_hammer = (lower_wick > 1.8 * body) and (upper_wick < body)
    
    if is_hammer:
        hammers.append({
            "timestamp": candle['timestamp'],
            "price": low, # Anchor at the low
            "type": "Hammer"
        })

print(f"🔨 Detect: Found {len(hammers)} Hammer patterns (Formula: lower_wick > 1.8*body & upper_wick < body)")

# Read Wave Numbering Data
wave_data = []
waves_path = os.path.join(current_dir, "battle_waves_number.json")
if os.path.exists(waves_path):
    print(f"🌊 Reading Waves: {waves_path}")
    with open(waves_path, 'r') as f:
        wave_data = json.load(f)

# HTML Template
# HTML Template (Interactive Sidebar Version)
html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sovereign Battle Dump Visualization</title>
    <script src="https://cdn.jsdelivr.net/npm/klinecharts/dist/klinecharts.min.js"></script>
    <style>
        body {{ margin: 0; background-color: #191919; color: #ccc; font-family: 'Roboto', sans-serif; overflow: hidden; }}
        #chart {{ width: 100vw; height: 100vh; }}
        
        /* Sidebar Controls */
        #controls {{
            position: absolute; top: 60px; left: 10px; z-index: 200;
            background: rgba(30, 30, 30, 0.95); padding: 10px; border-radius: 8px;
            border: 1px solid #444; box-shadow: 0 4px 15px rgba(0,0,0,0.5);
            min-width: 140px; transition: transform 0.3s ease;
        }}
        #controls h3 {{ margin: 0 0 10px 0; font-size: 14px; color: #00EDA0; border-bottom: 1px solid #555; padding-bottom: 5px; cursor: pointer; }}
        .layer-item {{ display: flex; align-items: center; margin-bottom: 8px; font-size: 13px; cursor: pointer; }}
        .layer-item:last-child {{ margin-bottom: 0; }}
        .layer-item input {{ margin-right: 8px; cursor: pointer; accent-color: #00EDA0; }}
        .layer-item span {{ user-select: none; }}
        .minimized {{ transform: translateX(-160px); }}
        #toggle-btn {{ position: absolute; right: -25px; top: 5px; width: 25px; height: 25px; background: #333; color: #fff; border-radius: 0 4px 4px 0; display: flex; align-items: center; justify-content: center; cursor: pointer; font-size: 12px; }}

        #info {{
            position: absolute; top: 10px; left: 60px; z-index: 100;
            background: rgba(0,0,0,0.7); padding: 5px 10px; border-radius: 4px;
            height: 40px; line-height: 40px;
            font-size: 16px; pointer-events: none;
            border-left: 4px solid #00EDA0;
        }}
        #stats {{
            position: absolute; top: 10px; right: 10px; z-index: 100;
            background: rgba(25, 25, 25, 0.9); padding: 15px; border-radius: 8px;
            border: 1px solid #333; font-size: 14px; line-height: 1.6;
            color: #efefef; box-shadow: 0 4px 20px rgba(0,0,0,0.6);
            min-width: 250px;
        }}
        .stat-item {{ display: flex; justify-content: space-between; margin-bottom: 5px; border-bottom: 1px solid #333; padding-bottom: 3px; }}
        .stat-label {{ color: #999; font-weight: 500; }}
        .stat-value {{ font-weight: bold; color: #00EDA0; }}
        .stat-neg {{ color: #ef5350; }}
    </style>
</head>
<body>
    <div id="info">Sovereign Battle Analysis | Candles: {len(chart_data)}</div>
    
    <!-- Layer Control Sidebar -->
    <div id="controls">
        <div id="toggle-btn" onclick="document.getElementById('controls').classList.toggle('minimized')">☰</div>
        <h3>👁️ Layers</h3>
        <label class="layer-item"><input type="checkbox" checked onchange="toggleLayer('trades', this.checked)"> <span>Trades</span></label>
        <label class="layer-item"><input type="checkbox" checked onchange="toggleLayer('swings', this.checked)"> <span>ZigZag (Swings)</span></label>
        <label class="layer-item"><input type="checkbox" checked onchange="toggleLayer('waves', this.checked)"> <span>Wave Labels</span></label>
        <label class="layer-item"><input type="checkbox" checked onchange="toggleLayer('hammers', this.checked)"> <span>Hammers</span></label>
        <label class="layer-item"><input type="checkbox" checked onchange="toggleLayer('indicators', this.checked)"> <span>Indicators</span></label>
    </div>

    <div id="stats">
        <div style="font-size: 16px; font-weight: bold; margin-bottom: 10px; color: #fff; border-bottom: 2px solid #00EDA0; padding-bottom: 5px;">Performance Report</div>
        <div class="stat-item"><span class="stat-label">Strategy</span> <span class="stat-value">{strategy_name}</span></div>
        <div class="stat-item"><span class="stat-label">Balance</span> <span><span class="stat-value">  </span> <span class="stat-neg">(-72.44%)</span></span></div>
        <div class="stat-item"><span class="stat-label">Total Trades</span> <span class="stat-value"> </span></div>
        <div class="stat-item"><span class="stat-label">Win Rate</span> <span class="stat-value"> </span></div>
        <div class="stat-item" style="margin-top: 5px;"><span class="stat-label">Indicators</span> <span class="stat-value" style="color: #888; font-size: 11px;">{', '.join(indicators_to_show)}</span></div>
    </div>
    <div id="chart"></div>
    <script>
        const kLineDataList = {json.dumps(chart_data)};
        const tradeData = {json.dumps(trades_data)};
        const detectedIndicators = {json.dumps(indicators_to_show)};
        const swingData = {json.dumps(swing_json)};
        const hammerData = {json.dumps(hammers)};
        const waveData = {json.dumps(wave_data)};

        let chart;

        function initChart() {{
            chart = klinecharts.init('chart');
            chart.setStyles({{
                grid: {{ horizontal: {{ color: '#333' }}, vertical: {{ color: '#333' }} }},
                candle: {{ bar: {{ upColor: '#26a69a', downColor: '#ef5350', noChangeColor: '#888888' }} }}
            }});
            chart.applyNewData(kLineDataList);
            
            // Draw Everything Initially
            drawIndicators();
            drawTrades();
            drawSwings();
            drawHammers();
            drawWaves();
        }}

        // --- Layer Management Functions ---

        let indicatorStates = {{}}; // Map: name -> paneId

        function toggleLayer(groupId, isVisible) {{
            if (groupId === 'indicators') {{
                if (isVisible) {{
                    drawIndicators();
                }} else {{
                    detectedIndicators.forEach(ind => {{
                        if (indicatorStates[ind]) {{
                            chart.removeIndicator(indicatorStates[ind], ind);
                            delete indicatorStates[ind];
                        }}
                    }});
                }}
                return;
            }}

            if (isVisible) {{
                if (groupId === 'trades') drawTrades();
                if (groupId === 'swings') drawSwings();
                if (groupId === 'waves') drawWaves();
                if (groupId === 'hammers') drawHammers();
            }} else {{
                chart.removeOverlay({{ groupId: groupId }});
            }}
        }}

        function drawIndicators() {{
            // 1. Cleanup first to avoid duplicates
            detectedIndicators.forEach(ind => {{
                if (indicatorStates[ind]) {{
                     chart.removeIndicator(indicatorStates[ind], ind);
                     delete indicatorStates[ind];
                }}
            }});

            // 2. Create new
            detectedIndicators.forEach(ind => {{
                try {{
                    if (ind === 'BOLL' || ind === 'MA' || ind === 'EMA') {{
                        chart.createIndicator(ind, false, {{ id: 'candle_pane' }});
                        indicatorStates[ind] = 'candle_pane';
                    }} else {{
                        // createIndicator returns the new paneId (or existing one)
                        const paneId = chart.createIndicator(ind, false);
                        if (paneId) indicatorStates[ind] = paneId;
                    }}
                }} catch(e) {{ console.warn(e); }}
            }});
        }}

        function drawTrades() {{
            // Avoid duplicates by removing first
            chart.removeOverlay({{ groupId: 'trades' }});
            
            tradeData.forEach(trade => {{
                 try {{
                    const isBuy = trade.direction === 'LONG' || trade.direction === 'BUY';
                    const isExit = trade.direction === 'EXIT';
                    
                    let label = trade.direction;
                    
                    // Logic: Show PnL ONLY on Exit
                    if (isExit) {{
                         label += (trade.pnl > 0 ? ' | +' : ' | ') + trade.pnl.toFixed(2) + '$';
                    }} 
                    // Entries (LONG/SHORT) show just the direction, clean.
                    
                    let bgColor = 'rgba(80, 80, 80, 0.9)';
                    let textColor = '#fff';
                    let borderColor = '#666';

                    if (isBuy) {{
                        bgColor = 'rgba(0, 237, 160, 0.2)'; borderColor = '#00EDA0'; textColor = '#00EDA0';
                    }} else if (isExit) {{
                        bgColor = 'rgba(255, 215, 0, 0.2)'; borderColor = '#FFD700'; textColor = '#FFD700';
                    }} else {{
                        bgColor = 'rgba(255, 0, 92, 0.2)'; borderColor = '#FF005C'; textColor = '#FF005C';
                    }}
                    
                    // 1. Text Pill
                    chart.createOverlay({{
                        name: 'simpleAnnotation',
                        groupId: 'trades',
                        extendData: label,
                        points: [{{ timestamp: trade.timestamp, value: trade.price }}],
                        styles: {{
                            content: {{
                                text: (data) => data.extendData,
                                color: textColor,
                                backgroundColor: bgColor,
                                borderRadius: 15, borderWidth: 2, borderColor: borderColor,
                                paddingLeft: 8, paddingRight: 8, paddingTop: 4, paddingBottom: 4,
                                textSize: 11, fontWeight: 'bold'
                            }},
                            line: {{ color: borderColor, size: 2, dashedValue: [4, 4] }}
                        }}
                    }});

                    // 2. Circle Marker
                    chart.createOverlay({{
                        name: 'circle',
                        groupId: 'trades',
                        paneId: 'candle_pane',
                        points: [{{ timestamp: trade.timestamp, value: trade.price }}],
                        styles: {{
                            circle: {{ color: isBuy ? '#00EDA0' : '#FF005C', radius: 5 }}
                        }}
                    }});
                }} catch (e) {{ console.error(e); }}
            }});
        }}

        function drawSwings() {{
            chart.removeOverlay({{ groupId: 'swings' }});
            if (swingData.length > 1) {{
                // Segments
                for (let i = 0; i < swingData.length - 1; i++) {{
                    const p1 = swingData[i];
                    const p2 = swingData[i+1];
                    chart.createOverlay({{
                        name: 'segment',
                        groupId: 'swings',
                        paneId: 'candle_pane',
                        points: [
                            {{ timestamp: Math.floor(p1.timestamp), value: p1.price }},
                            {{ timestamp: Math.floor(p2.timestamp), value: p2.price }}
                        ],
                        styles: {{ line: {{ color: '#FFD700', size: 2 }} }}
                    }});
                }}
                // Points
                swingData.forEach(s => {{
                    chart.createOverlay({{
                        name: 'circle',
                        groupId: 'swings',
                        paneId: 'candle_pane',
                        points: [{{ timestamp: Math.floor(s.timestamp), value: s.price }}],
                        styles: {{ circle: {{ color: s.type === "High Swing" ? '#00EDA0' : '#FF005C', radius: 3 }} }}
                    }});
                }});
            }}
        }}

        function drawHammers() {{
             chart.removeOverlay({{ groupId: 'hammers' }});
             hammerData.forEach(h => {{
                chart.createOverlay({{
                    name: 'simpleAnnotation',
                    groupId: 'hammers',
                    extendData: '🔨',
                    points: [{{ timestamp: h.timestamp, value: h.price }}],
                    styles: {{
                        content: {{
                            text: (data) => data.extendData,
                            color: '#FFF',
                            backgroundColor: 'rgba(255, 140, 0, 0.6)', borderRadius: 4,
                            paddingLeft: 2, paddingRight: 2, paddingTop: 0, paddingBottom: 0
                        }},
                        offset: [0, 20]
                    }}
                }});
             }});
        }}

        function drawWaves() {{
             chart.removeOverlay({{ groupId: 'waves' }});
             let lastWaves = 0;
             let lastFlat = "";
             let lastSignal = "";

             waveData.forEach(w => {{
                if (!w.timestamp) return;
                let shouldDraw = false;
                let text = "";
                let color = "#888";
                
                if (w.sub_waves !== lastWaves) {{
                    shouldDraw = true;
                    if (w.sub_waves > 0) {{ text += "🌊:" + w.sub_waves + " "; color = "#00EDA0"; }}
                    lastWaves = w.sub_waves;
                }}
                
                if (w.flat_type && w.flat_type !== lastFlat && w.flat_type !== "UNCLEAR" && w.flat_type !== "UNKNOWN") {{
                    shouldDraw = true;
                    let shortName = w.flat_type.replace("REGULAR_", "Reg").replace("RUNNING_", "Run").replace("EXPANDED_", "Exp");
                    text += shortName;
                    if (w.flat_type.includes("COMPLETE")) color = "#FFD700"; 
                    lastFlat = w.flat_type;
                }}
                
                if (w.signal && w.signal !== lastSignal && w.signal !== "WAITING") {{
                     shouldDraw = true; text += " | " + w.signal; lastSignal = w.signal;
                }}

                if (shouldDraw && text !== "") {{
                     chart.createOverlay({{
                        name: 'simpleAnnotation',
                        groupId: 'waves',
                        extendData: text,
                        points: [{{ timestamp: w.timestamp, value: w.origin_price }}],
                        styles: {{
                            content: {{
                                text: (data) => data.extendData,
                                color: '#000', backgroundColor: color, borderRadius: 3,
                                paddingLeft: 3, paddingRight: 3, paddingTop: 1, paddingBottom: 1, textSize: 10
                            }},
                            offset: [0, -40]
                        }}
                    }});
                }}
             }});
        }}

        // Start
        initChart();
    </script>
</body>
</html>"""

with open(output_html, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"✅ Generated Chart: {output_html}")
