import json
import os
import sys

# Paths
current_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.abspath(os.path.join(current_dir, "../../battle_data_dump.json"))
output_html = os.path.join(current_dir, "battle_dump_chart.html")

print(f"📂 Reading Data: {json_path}")

try:
    with open(json_path, 'r') as f:
        raw_klines = json.load(f)
except FileNotFoundError:
    print("❌ Error: battle_data_dump.json not found!")
    sys.exit(1)

# Transform Data for KlineCharts
# Raw: [time, open, high, low, close, volume, ...]
# Target: { timestamp, open, high, low, close, volume }
chart_data = []
for k in raw_klines:
    chart_data.append({
        "timestamp": k[0],
        "open": float(k[1]),
        "high": float(k[2]),
        "low": float(k[3]),
        "close": float(k[4]),
        "volume": float(k[5])
    })

print(f"📊 Processing {len(chart_data)} candles...")

# Read Trades if available
trades_path = os.path.abspath(os.path.join(current_dir, "../../battle_trades_dump.json"))
trades_data = []
if os.path.exists(trades_path):
    print(f"📂 Reading Trades: {trades_path}")
    with open(trades_path, 'r') as f:
        trades_data = json.load(f)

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
            font-size: 12px; pointer-events: none;
        }}
    </style>
</head>
<body>
    <div id="info">Battle Dump Data | Count: {len(chart_data)} | Trades: {len(trades_data)}</div>
    <div id="chart"></div>
    <script>
        // Data injected by Python
        const kLineDataList = {json.dumps(chart_data)};
        const tradeData = {json.dumps(trades_data)};

        // Initialize Chart
        const chart = klinecharts.init('chart');
        
        // Styles (Sovereign Dark Mode)
        chart.setStyles({{
            grid: {{
                horizontal: {{ color: '#333' }},
                vertical: {{ color: '#333' }}
            }},
            candle: {{
                bar: {{
                    upColor: '#26a69a',
                    downColor: '#ef5350',
                    noChangeColor: '#888888'
                }}
            }}
        }});

        // Load Data
        chart.applyNewData(kLineDataList);
        
        // Add Indicators
        chart.createIndicator('VOL');
        chart.createIndicator('MACD');
        
        // Add Trade Markers (Overlays)
        // We iterate trades and create annotations
        tradeData.forEach(t => {{
            // Approximate timestamp matching or direct time
            // t.exit_time is "2023-..." string. klinecharts uses timestamp int.
            // We need to match strings or convert python timestamp dump?
            // Actually forge dumps ISO string in 'timestamp' but the dump has raw INT ms in k[0].
            // Portfolio uses `current_time` string for execute logging.
            // But we need timestamp for chart.
            // Let's assume trade markers are complex.
            // Ideally we need the timestamp int in trade dump.
        }});
        
        // Simple Marker for Last Candle? No.
        
        // For now, Just Price Line?
    </script>
    <!-- Note: Trade markers require precise timestamp mapping. Currently skipped for simplicity. -->
</body>
</html>"""

with open(output_html, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"✅ Generated Chart: {output_html}")
