import pandas as pd
import json
import os
import numpy as np
from datetime import datetime

def generate_master_chart(parquet_file, csv_file, output_html):
    print(f"🎨 Generating Integrated Master Chart...")
    
    # 1. Load Data
    df = pd.read_parquet(parquet_file).reset_index()
    if 'timestamp' in df.columns:
        df['time'] = df['timestamp'].apply(lambda x: x.timestamp() if isinstance(x, datetime) else pd.to_datetime(x).timestamp())
    
    chart_data = df[['time', 'open', 'high', 'low', 'close', 'volume']].to_dict('records')
    
    # 2. Load Results
    results_df = pd.read_csv(csv_file)
    def safe_json_load(x):
        try:
            if pd.isna(x) or str(x).strip() == "" or str(x).strip() == "{}":
                return {}
            return json.loads(str(x).replace("'", '"'))
        except:
            return {}
            
    results_df['debug_waves'] = results_df['debug_waves'].apply(safe_json_load)
    
    signals = []
    for _, row in results_df.iterrows():
        debug = row['debug_waves']
        status = row['verdict']
        comment = row['comment']
        
        # Determine Color & Icon based on status
        color = "#2ebd85" if status == "LONG" else "#f6465d" if status == "SHORT" else "#f0b90b"
        icon = "🟢" if status == "LONG" else "🔴" if status == "SHORT" else "⚖️"
        
        sig = {
            "time": pd.to_datetime(row['timestamp']).timestamp(),
            "price": row['price'],
            "label": f"{icon} {status} ({row['confidence']:.1f}%)",
            "comment": comment,
            "color": color,
            "p1_idx": debug.get("p1_idx"),
            "p1_price": debug.get("p1_price"),
            "p3_idx": debug.get("p3_idx"),
            "p3_price": debug.get("p3_price"),
            "chronos": debug.get("chronos", "UNKNOWN")
        }
        signals.append(sig)

    # 3. HTML Template (Integrated View)
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Sovereign Master | Integrated Logic</title>
        <script src="https://unpkg.com/lightweight-charts@3.8.0/dist/lightweight-charts.standalone.production.js"></script>
        <style>
            body {{ margin:0; padding:20px; background:#0b0e11; color:#eaecef; font-family:sans-serif; }}
            .header {{ background:#1e2329; padding:15px; border-radius:8px; margin-bottom:20px; border:1px solid #30363d; display:flex; justify-content:space-between; align-items:center; }}
            #chart {{ height: 750px; width: 100%; border-radius:8px; overflow:hidden; border:1px solid #30363d; }}
            .legend {{ display:flex; gap:15px; font-size:12px; margin-top:10px; }}
            .tag {{ padding:2px 8px; border-radius:4px; }}
            .tag-long {{ background:#2ebd851a; color:#2ebd85; border:1px solid #2ebd85; }}
            .tag-short {{ background:#f6465d1a; color:#f6465d; border:1px solid #f6465d; }}
            .tag-wait {{ background:#f0b90b1a; color:#f0b90b; border:1px solid #f0b90b; }}
        </style>
    </head>
    <body>
        <div class="header">
            <div>
                <h1 style="margin:0; color:#f0b90b;">Sovereign Master: Integrated Logic 🛡️⚖️</h1>
                <div class="legend">
                    <span class="tag tag-long">🟢 LONG: Confirmed Entry</span>
                    <span class="tag tag-short">🔴 SHORT: Confirmed Entry</span>
                    <span class="tag tag-wait">⚖️ PATTERN: Blocked/Low Quality</span>
                </div>
            </div>
            <div style="text-align:right;">
                <p style="margin:0; opacity:0.6;">Symbol: BTCUSDT | Frame: 15m</p>
                <p style="margin:0; font-size:12px;">The Three Levels of Truth: Radar + Geometry + Quality</p>
            </div>
        </div>
        <div id="chart"></div>
        <script>
            const chart = LightweightCharts.createChart(document.getElementById('chart'), {{
                layout: {{ backgroundColor: '#0b0e11', textColor: '#d1d4dc' }},
                grid: {{ vertLines: {{ color: '#1f222d' }}, horzLines: {{ color: '#1f222d' }} }},
                crosshair: {{ mode: LightweightCharts.CrosshairMode.Normal }},
                priceScale: {{ borderColor: '#485c7b' }},
                timeScale: {{ borderColor: '#485c7b', timeVisible: true }},
            }});

            const candleSeries = chart.addCandlestickSeries({{
                upColor: '#2ebd85', downColor: '#f6465d', borderVisible: false,
                wickUpColor: '#2ebd85', wickDownColor: '#f6465d'
            }});
            
            const rawData = {json.dumps(chart_data)};
            candleSeries.setData(rawData);

            const signals = {json.dumps(signals)};
            const markers = [];
            
            signals.forEach(sig => {{
                markers.push({{
                    time: sig.time,
                    position: sig.label.includes('LONG') ? 'belowBar' : 'aboveBar',
                    color: sig.color,
                    shape: sig.label.includes('LONG') ? 'arrowUp' : (sig.label.includes('SHORT') ? 'arrowDown' : 'circle'),
                    text: sig.label
                }});

                // Draw Geometry Lines (P1 to P3)
                if (sig.p1_idx !== null && sig.p3_idx !== null) {{
                    // Note: Drawing lines in lightweight charts requires a separate series or technical workaround.
                    // For now, we rely on the marker position and price tags.
                }}
            }});
            
            candleSeries.setMarkers(markers);

            chart.timeScale().fitContent();
        </script>
    </body>
    </html>
    """
    
    with open(output_html, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ Master Chart Saved: {output_html}")
    return output_html

if __name__ == "__main__":
    # Find the latest report
    import glob
    reports = glob.glob("docs/REPORTS/PURE_LOGIC/pure_lab_*.csv")
    if not reports:
        print("❌ No reports found. Run pure_logic_engine.py first.")
    else:
        latest_report = max(reports, key=os.path.getctime)
        generate_master_chart(
            "data/parquet_db/BTCUSDT_15m.parquet",
            latest_report,
            "MASTER_VIEWER.html"
        )
