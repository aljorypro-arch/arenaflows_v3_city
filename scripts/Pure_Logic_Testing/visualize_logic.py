import pandas as pd
import json
import os
import glob
from datetime import datetime

def generate_html_report(parquet_file, csv_file, output_html):
    print(f"📊 Generating Visual Report...")
    
    # 1. Load Data
    df = pd.read_parquet(parquet_file)
    signals_df = pd.read_csv(csv_file)
    
    # 2. Filter data to match visual scope (last part of data)
    last_ts = signals_df['timestamp'].iloc[0]
    df = df[df['timestamp'] >= last_ts].copy()
    
    # 3. Prepare Chart Data
    chart_data = []
    for _, row in df.iterrows():
        chart_data.append({
            "time": int(pd.Timestamp(row['timestamp']).timestamp()),
            "open": float(row['open']),
            "high": float(row['high']),
            "low": float(row['low']),
            "close": float(row['close'])
        })
        
    # 4. Prepare Markers (Signals)
    markers = []
    for _, row in signals_df.iterrows():
        is_hit = row['is_hit']
        direction = row['verdict']
        
        color = "#2ebd85" if direction == "LONG" else "#f6465d"
        shape = "arrowUp" if direction == "LONG" else "arrowDown"
        text = f"{direction} {'✅' if is_hit else '❌'} ({row['confidence']:.1f}%)"
        
        markers.append({
            "time": int(pd.Timestamp(row['timestamp']).timestamp()),
            "position": "belowBar" if direction == "LONG" else "aboveBar",
            "color": color,
            "shape": shape,
            "text": text
        })

    # 5. HTML Template with TradingView Lightweight Charts
    html_template = f"""
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>Sovereign Logic Lab | Visual Viewer</title>
    <script src="https://unpkg.com/lightweight-charts/dist/lightweight-charts.standalone.production.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 20px;
            background-color: #0b0e11;
            color: #eaecef;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 20px;
            background: #1e2329;
            border-radius: 8px;
            margin-bottom: 20px;
            border: 1px solid #30363d;
        }}
        #chart-container {{
            width: 100%;
            height: 700px;
            background: #161a1e;
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid #30363d;
        }}
        .stats {{
            display: flex;
            gap: 20px;
        }}
        .stat-item {{
            text-align: center;
        }}
        .stat-value {{
            font-size: 1.2em;
            font-weight: bold;
            color: #f0b90b;
        }}
    </style>
</head>
<body>
    <div class="header">
        <div>
            <h1 style="margin:0; font-size: 1.5em; color: #f0b90b;">🛡️ Sovereign Logic Lab</h1>
            <p style="margin:5px 0 0 0; color: #848e9c;">Visualizing Atomic Signal Integrity</p>
        </div>
        <div class="stats">
            <div class="stat-item">
                <div style="color: #848e9c;">Signals</div>
                <div class="stat-value">{len(signals_df)}</div>
            </div>
            <div class="stat-item">
                <div style="color: #848e9c;">Hit Rate</div>
                <div class="stat-value" style="color: #2ebd85;">{(signals_df['is_hit'].mean()*100):.1f}%</div>
            </div>
        </div>
    </div>

    <div id="chart-container"></div>

    <script>
        const chart = LightweightCharts.createChart(document.getElementById('chart-container'), {{
            layout: {{
                backgroundColor: '#161a1e',
                textColor: '#d1d4dc',
            }},
            grid: {{
                vertLines: {{ color: '#2b2f3a' }},
                horzLines: {{ color: '#2b2f3a' }},
            }},
            crosshair: {{
                mode: LightweightCharts.CrosshairMode.Normal,
            }},
            rightPriceScale: {{
                borderColor: '#2b2f3a',
            }},
            timeScale: {{
                borderColor: '#2b2f3a',
                timeVisible: true,
                secondsVisible: false,
            }},
        }});

        const candleSeries = chart.addCandlestickSeries({{
            upColor: '#2ebd85',
            downColor: '#f6465d',
            borderVisible: false,
            wickUpColor: '#2ebd85',
            wickDownColor: '#f6465d',
        }});

        const data = {json.dumps(chart_data)};
        candleSeries.setData(data);

        const markers = {json.dumps(markers)};
        candleSeries.setMarkers(markers);

        chart.timeScale().fitContent();

        window.addEventListener('resize', () => {{
            chart.applyOptions({{ 
                width: document.getElementById('chart-container').clientWidth,
                height: 700
            }});
        }});
    </script>
</body>
</html>
    """
    
    with open(output_html, "w", encoding="utf-8") as f:
        f.write(html_template)
    print(f"🚀 Visual Report Published: {output_html}")

if __name__ == "__main__":
    # Find latest CSV in reports
    list_of_files = glob.glob('docs/REPORTS/PURE_LOGIC/*.csv')
    if not list_of_files:
        print("❌ No CSV reports found. Run pure_logic_engine.py first.")
    else:
        latest_file = max(list_of_files, key=os.path.getctime)
        generate_html_report(
            "data/parquet_db/BTCUSDT_15m.parquet",
            latest_file,
            "docs/REPORTS/PURE_LOGIC/LOGIC_VIEWER.html"
        )
