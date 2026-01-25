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
            # Parse time "2026-01-16 04:00" -> timestamp
            try:
                dt = datetime.strptime(t['entry_time'], "%Y-%m-%d %H:%M")
                ts = int(dt.timestamp() * 1000)
                # We need an approximate price if not present, but battle_dump sends entry_price
                # Check keys in battle_trades_dump: entry_price exists?
                # Actually, earlier view showed: {"symbol":.., "entry_time":.., "pnl":..}
                # It does NOT show entry_price explicitly in the snippet?
                # Wait, step 1378 code: portfolio.execute sets "entry_price".
                # But history list appends {"symbol", "direction", "pnl", "entry_time", "exit_time"}
                # It does NOT store entry_price in history.
                # So we must estimate price from candles? Or just use 0? 
                # Annotations need a price point.
                # I will modify this to match timestamp to candle open/close.
                t['timestamp'] = ts
                t['price'] = 0 # Placeholder, JS loop will need to find meaningful price or we use candle data here.
                # Actually, let's find price from chart_data lookup map
                trades_data.append(t)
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

from src.lab.SwingMACD_v10 import SwingMACD_v10

print("🌊 Calculating SwingMACD Zig-Zag...")
swing_points = []
try:
    df_klines = pd.DataFrame(chart_data)
    # SwingMACD needs column names: time, high, low, close
    df_klines.rename(columns={'timestamp': 'time'}, inplace=True)
    
    sm = SwingMACD_v10()
    results = sm.calculate(df_klines)
    
    for r in results:
        if r['swing_type']:
            swing_points.append({
                "timestamp": r['time'],
                "price": r['price_at_swing'],
                "type": r['swing_type']
            })
except Exception as e:
    print(f"⚠️ SwingMACD Error: {e}")

swing_json = swing_points
print(f"✅ Found {len(swing_json)} momentum swings.")

# HTML Template
html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sovereign Battle Dump Visualization</title>
    <script src="https://cdn.jsdelivr.net/npm/klinecharts/dist/klinecharts.min.js"></script>
    <style>
        body {{ margin: 0; background-color: #191919; color: #ccc; font-family: 'Roboto', sans-serif; }}
        #chart {{ width: 100vw; height: 100vh; }}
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
    <div id="stats">
        <div style="font-size: 16px; font-weight: bold; margin-bottom: 10px; color: #fff; border-bottom: 2px solid #00EDA0; padding-bottom: 5px;">Performance Report</div>
        <div class="stat-item"><span class="stat-label">Strategy</span> <span class="stat-value">{strategy_name}</span></div>
        <div class="stat-item"><span class="stat-label">Balance</span> <span><span class="stat-value">$826.70</span> <span class="stat-neg">(-72.44%)</span></span></div>
        <div class="stat-item"><span class="stat-label">Total Trades</span> <span class="stat-value">255</span></div>
        <div class="stat-item"><span class="stat-label">Win Rate</span> <span class="stat-value">42.0%</span></div>
        <div class="stat-item" style="margin-top: 5px;"><span class="stat-label">Indicators</span> <span class="stat-value" style="color: #888; font-size: 11px;">{', '.join(indicators_to_show)}</span></div>
    </div>
    <div id="chart"></div>
    <script>
        const kLineDataList = {json.dumps(chart_data)};
        const tradeData = {json.dumps(trades_data)};
        const detectedIndicators = {json.dumps(indicators_to_show)};
        const chart = klinecharts.init('chart');
        
        chart.setStyles({{
            grid: {{ horizontal: {{ color: '#333' }}, vertical: {{ color: '#333' }} }},
            candle: {{ bar: {{ upColor: '#26a69a', downColor: '#ef5350', noChangeColor: '#888888' }} }}
        }});
        
        chart.applyNewData(kLineDataList);
        
        // Dynamically Create Detected Indicators
        detectedIndicators.forEach(ind => {{
            try {{
                if (ind === 'BOLL' || ind === 'MA' || ind === 'EMA') {{
                    // Overlay indicators on the main price pane
                    chart.createIndicator(ind, false, {{ id: 'candle_pane' }});
                }} else {{
                    // Oscillator indicators on separate panes
                    chart.createIndicator(ind);
                }}
            }} catch(e) {{
                console.warn("Could not load indicator:", ind);
            }}
        }});
        
        // Trades Visualization Logic
        tradeData.forEach(trade => {{
            try {{
                // Support both BUY (old) and LONG (new) terminology
                const isBuy = trade.direction === 'LONG' || trade.direction === 'BUY';
                const label = (isBuy ? 'LONG' : 'SHORT') + ' | ' + (trade.pnl > 0 ? '+' : '') + trade.pnl.toFixed(2) + '$';
                
                chart.createOverlay({{
                    name: 'simpleAnnotation',
                    extendData: label,
                    points: [{{ timestamp: trade.timestamp, value: trade.price }}],
                    styles: {{
                        content: {{
                            text: (data) => data.extendData,
                            color: '#fff',
                            backgroundColor: trade.pnl > 0 ? 'rgba(0, 200, 0, 0.7)' : 'rgba(200, 0, 0, 0.7)',
                            borderRadius: 4,
                            paddingLeft: 4,
                            paddingRight: 4,
                            paddingTop: 2,
                            paddingBottom: 2
                        }},
                        line: {{
                            color: isBuy ? '#00EDA0' : '#FF005C',
                            size: 2,
                            dashedValue: [2, 2]
                        }}
                    }}
                }});
            }} catch (e) {{
                console.error("Overlay Error:", e);
            }}
        }});

        // SwingMACD Zig-Zag Visualization
        const swingData = {json.dumps(swing_json)};
        console.log("🌊 Swing Points Data:", swingData);
        
        if (swingData.length > 1) {{
            try {{
                // 1. Draw individual segments between swing points for highest compatibility
                for (let i = 0; i < swingData.length - 1; i++) {{
                    const p1 = swingData[i];
                    const p2 = swingData[i+1];
                    
                    chart.createOverlay({{
                        name: 'segment',
                        paneId: 'candle_pane',
                        points: [
                            {{ timestamp: Math.floor(p1.timestamp), value: p1.price }},
                            {{ timestamp: Math.floor(p2.timestamp), value: p2.price }}
                        ],
                        styles: {{
                            line: {{
                                color: '#FFD700', // Royal Gold
                                size: 2,
                                style: 'solid'
                            }}
                        }}
                    }});
                }}

                // 2. Draw markers at each peak/trough
                swingData.forEach(s => {{
                    chart.createOverlay({{
                        name: 'circle',
                        paneId: 'candle_pane',
                        points: [{{ timestamp: Math.floor(s.timestamp), value: s.price }}],
                        styles: {{
                            circle: {{
                                color: s.type === "High Swing" ? '#00EDA0' : '#FF005C',
                                radius: 3
                            }}
                        }}
                    }});
                }});
                
                console.log("✅ SwingMACD Segments and Markers Created.");
            }} catch (e) {{
                console.error("❌ SwingMACD Overlay Error:", e);
            }}
        }}
        console.log("Trades Loaded:", tradeData.length);
    </script>
</body>
</html>"""

with open(output_html, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"✅ Generated Chart: {output_html}")
