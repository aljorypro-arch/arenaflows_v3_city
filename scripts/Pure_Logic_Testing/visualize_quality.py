import pandas as pd
import json
import os
import numpy as np

def generate_quality_chart(parquet_file, csv_file, output_html):
    print(f"🎨 Generating Atomic Quality Chart...")
    
    # 1. Load Data
    df = pd.read_parquet(parquet_file).reset_index()
    q_df = pd.read_csv(csv_file)
    
    if q_df.empty:
        print("⚠️ No quality signals to visualize.")
        return

    # Convert timestamps and Sort
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp')
    q_df['timestamp'] = pd.to_datetime(q_df['timestamp'])
    q_df = q_df.sort_values('timestamp')
    
    # Context window
    first_ts = q_df['timestamp'].iloc[0]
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
    for _, row in q_df.iterrows():
        is_pass = row['verdict'] == "PASS"
        color = "#2ebd85" if is_pass else "#f6465d"
        shape = "arrowUp" if "Low" in row['type'] else "arrowDown"
        
        # Details for hover/text
        c_status = row.get('chronos', 'Unknown')
        text = f"{row['total']:.0f}% ({c_status})"
        
        markers.append({
            "time": int(row['timestamp'].timestamp()),
            "position": "belowBar" if "Low" in row['type'] else "aboveBar",
            "color": color,
            "shape": shape,
            "text": text
        })

    # 4. HTML Template
    html_template = f"""
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>Sovereign Quality | Atomic Test</title>
    <script src="https://unpkg.com/lightweight-charts@3.8.0/dist/lightweight-charts.standalone.production.js"></script>
    <style>
        body {{ margin:0; padding:20px; background:#0b0e11; color:#eaecef; font-family:sans-serif; }}
        .header {{ background:#1e2329; padding:15px; border-radius:8px; margin-bottom:20px; border:1px solid #30363d; }}
        #chart {{ width:100%; height:700px; background:#161a1e; border-radius:12px; border:1px solid #30363d; }}
        .legend {{ display:flex; gap:20px; margin-top:10px; }}
        .legend-item {{ display:flex; align-items:center; gap:5px; }}
        .box {{ width:15px; height:15px; border-radius:3px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1 style="color:#f0b90b; margin:0;">💎 Atomic Quality: Scoring Dissection</h1>
        <p style="color:#848e9c; margin:5px 0 0 0;">تحليل سبب رفض أو قبول كل فرصة هندسية بناءً على درجة الجودة</p>
        <div class="legend">
            <div class="legend-item"><div class="box" style="background:#2ebd85;"></div> مقبول (> 60%)</div>
            <div class="legend-item"><div class="box" style="background:#f6465d;"></div> مرفوض (< 60%)</div>
        </div>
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
    print(f"🚀 Atomic Quality Chart Published: {output_html}")

if __name__ == "__main__":
    if os.path.exists("docs/REPORTS/PURE_LOGIC/atomic_quality.csv"):
        generate_quality_chart(
            "data/parquet_db/BTCUSDT_15m.parquet",
            "docs/REPORTS/PURE_LOGIC/atomic_quality.csv",
            "docs/REPORTS/PURE_LOGIC/QUALITY_VIEWER.html"
        )
    else:
        print("❌ Quality CSV not found. Run atomic_quality.py first.")
