import pandas as pd
import json
import os
import numpy as np

def generate_geometry_chart(parquet_file, csv_file, output_html):
    print(f"🎨 Generating Improved Geometry Chart...")
    
    # 1. Load Data
    df = pd.read_parquet(parquet_file).reset_index()
    geo_df = pd.read_csv(csv_file)
    
    if geo_df.empty:
        print("⚠️ No geometry signals to visualize.")
        return

    # Convert timestamps and Sort
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp')
    
    geo_df['timestamp'] = pd.to_datetime(geo_df['timestamp'])
    geo_df = geo_df.sort_values('timestamp')
    
    # Context window
    first_ts = geo_df['timestamp'].iloc[0]
    df = df[df['timestamp'] >= (first_ts - pd.Timedelta(hours=48))].copy()
    
    # 2. Prepare Chart Data
    df = df.replace({np.nan: None})
    chart_data = []
    for _, row in df.iterrows():
        chart_data.append({
            "time": int(row['timestamp'].timestamp()),
            "open": float(row['open']),
            "high": float(row['high']),
            "low": float(row['low']),
            "close": float(row['close'])
        })
        
    # 3. Prepare Markers
    markers = []
    for _, row in geo_df.iterrows():
        s_type = row['type']
        color = "#00d2ff" 
        shape = "arrowUp" if "Low" in s_type else "arrowDown"
        
        markers.append({
            "time": int(row['timestamp'].timestamp()),
            "position": "belowBar" if "Low" in s_type else "aboveBar",
            "color": color,
            "shape": shape,
            "text": f"Geo-{s_type}"
        })

    # 4. HTML Template
    html_template = f"""
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>Sovereign Geometry | Fixed</title>
    <script src="https://unpkg.com/lightweight-charts@3.8.0/dist/lightweight-charts.standalone.production.js"></script>
    <style>
        body {{ margin:0; padding:20px; background:#0b0e11; color:#eaecef; font-family:sans-serif; }}
        .header {{ background:#1e2329; padding:15px; border-radius:8px; margin-bottom:20px; border:1px solid #30363d; }}
        #chart {{ width:100%; height:700px; background:#161a1e; border-radius:12px; border:1px solid #30363d; }}
    </style>
</head>
<body>
    <div class="header">
        <h1 style="color:#00d2ff; margin:0;">📐 Atomic Geometry: Sweep Logic (Fixed)</h1>
        <p style="color:#848e9c;">تم إصلاح عرض الفرص الهندسية</p>
    </div>
    <div id="chart"></div>
    <script>
        const chart = LightweightCharts.createChart(document.getElementById('chart'), {{
            layout: {{ backgroundColor: '#161a1e', textColor: '#d1d4dc' }},
            grid: {{ vertLines: {{ color: '#2b2f3a' }}, horzLines: {{ color: '#2b2f3a' }} }},
            timeScale: {{ timeVisible: true, borderVisible: false }}
        }});
        const candleSeries = chart.addCandlestickSeries({{ upColor: '#2ebd85', downColor: '#f6465d' }});
        candleSeries.setData({json.dumps(chart_data)});
        candleSeries.setMarkers({json.dumps(markers)});
        chart.timeScale().fitContent();
    </script>
</body>
</html>
    """
    with open(output_html, "w", encoding="utf-8") as f:
        f.write(html_template)
    print(f"🚀 Fixed Geometry Viewer: {output_html}")

if __name__ == "__main__":
    generate_geometry_chart(
        "data/parquet_db/BTCUSDT_15m.parquet",
        "docs/REPORTS/PURE_LOGIC/atomic_geometry.csv",
        "docs/REPORTS/PURE_LOGIC/GEOMETRY_VIEWER.html"
    )
