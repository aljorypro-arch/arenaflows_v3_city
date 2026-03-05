import os
import json

def generate_sovereign_dashboard():
    data_dir = "data/validity_test"
    output_file = "docs/v4_truth_dashboard.html"
    
    # اكتساب كافة الملفات المتوفرة برمجياً
    json_files = [f for f in os.listdir(data_dir) if f.endswith(".json") and f.startswith("v4_truth_")]
    
    all_data = {}
    for fname in json_files:
        # استخراج اسم المحفز أو البوابة من اسم الملف
        # v4_truth_ZIGZAG_BULL_A.json -> A
        # v4_truth_CUSTOM_SOVEREIGN_GATE.json -> CUSTOM_SOVEREIGN_GATE
        mode_key = fname.replace("v4_truth_ZIGZAG_BULL_", "").replace("v4_truth_CUSTOM_", "").replace(".json", "")
        
        path = os.path.join(data_dir, fname)
        with open(path, "r", encoding="utf-8") as f:
            all_data[mode_key] = json.load(f)

    # ترتيب المفاتيح لتبدأ بـ A, B, C, D ثم البقية
    modes = sorted(all_data.keys())

    # قالب HTML سيادي بتصميم Dark Mode و Glassmorphism
    html_template = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>Sovereign V4 Truth Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-2.24.1.min.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&family=Outfit:wght@500;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #0d0d0d;
            --card-bg: rgba(255, 255, 255, 0.03);
            --accent-color: #00f2ff;
            --text-primary: #e0e0e0;
            --text-secondary: #a0a0a0;
            --success: #00ff88;
            --danger: #ff3e3e;
        }
        body {
            background-color: var(--bg-color);
            color: var(--text-primary);
            font-family: 'Inter', sans-serif;
            margin: 0;
            padding: 20px;
            overflow-x: hidden;
        }
        header {
            text-align: center;
            padding: 40px 0;
            border-bottom: 1px solid rgba(255,255,255,0.1);
            margin-bottom: 30px;
        }
        h1 {
            font-family: 'Outfit', sans-serif;
            font-size: 2.5rem;
            margin: 0;
            background: linear-gradient(90deg, #fff, var(--accent-color));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        .summary-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }
        .card {
            background: var(--card-bg);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 15px;
            padding: 20px;
            backdrop-filter: blur(10px);
            transition: transform 0.3s ease;
        }
        .card:hover {
            transform: translateY(-5px);
            border-color: var(--accent-color);
        }
        .card h3 {
            margin: 0 0 10px 0;
            color: var(--text-secondary);
            font-size: 0.9rem;
            text-transform: uppercase;
        }
        .card .value {
            font-size: 1.8rem;
            font-weight: 700;
            font-family: 'Outfit', sans-serif;
        }
        .chart-container {
            background: var(--card-bg);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 20px;
            padding: 20px;
            margin-bottom: 40px;
        }
        .mode-selector {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            justify-content: center;
        }
        .btn {
            background: transparent;
            border: 1px solid var(--accent-color);
            color: var(--accent-color);
            padding: 10px 20px;
            border-radius: 30px;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.3s;
        }
        .btn.active, .btn:hover {
            background: var(--accent-color);
            color: #000;
        }
        footer {
            text-align: center;
            padding: 40px;
            color: var(--text-secondary);
            font-size: 0.8rem;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🏛️ لوحة تحكم الحقيقة السيادية (V4 Truth)</h1>
            <p style="color: var(--text-secondary)">تحليل صدق إشارات ZIGZAG_BULL - نافذة 24 ساعة (1440 دقيقة)</p>
        </header>

        <div class="mode-selector" id="mode-buttons">
            <!-- Dynamic Buttons -->
        </div>

        <div class="summary-cards" id="summary-section">
            <!-- Cards filled by JS -->
        </div>

        <div class="chart-container">
            <div id="mainChart" style="height: 600px;"></div>
        </div>

        <div class="chart-container">
            <div id="individualCharts" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 20px;">
                <!-- Individual curves -->
            </div>
        </div>

        <footer>
            ArenaFlows Sovereign Infrastructure © 2026 - Pure Logic, No Emotions.
        </footer>
    </div>

    <script>
        const rawData = """ + json.dumps(all_data) + """;
        const initialMode = '""" + (modes[0] if modes else "A") + """';

        function createButtons() {
            const container = document.getElementById('mode-buttons');
            Object.keys(rawData).forEach(mode => {
                const btn = document.createElement('button');
                btn.className = 'btn' + (mode === initialMode ? ' active' : '');
                btn.innerText = mode.length <= 2 ? 'محفز ' + mode : mode;
                btn.onclick = (e) => updateDashboard(mode, e.target);
                container.appendChild(btn);
            });
        }
        
        function updateDashboard(mode, targetBtn) {
            // Update UI buttons
            if(targetBtn) {
                document.querySelectorAll('.btn').forEach(b => b.classList.remove('active'));
                targetBtn.classList.add('active');
            }

            const data = rawData[mode] || [];
            
            // 1. Update Summary Cards
            let totalReturn = 0;
            let successCount = 0;
            let maxUP = 0;
            let maxDD = 0;

            data.forEach(tr => {
                const ret = ((tr.price_curve[tr.price_curve.length-1] - tr.entry_price) / tr.entry_price) * 100;
                totalReturn += ret;
                if(ret > 0) successCount++;
                
                const up = ((Math.max(...tr.price_curve) - tr.entry_price) / tr.entry_price) * 100;
                const dd = ((Math.min(...tr.price_curve) - tr.entry_price) / tr.entry_price) * 100;
                if(up > maxUP) maxUP = up;
                if(dd < maxDD) maxDD = dd;
            });

            const avgRet = data.length ? (totalReturn / data.length).toFixed(2) : 0;
            const successRate = data.length ? ((successCount / data.length) * 100).toFixed(1) : 0;

            document.getElementById('summary-section').innerHTML = `
                <div class="card"><h3>عدد الصفقات</h3><div class="value">${data.length}</div></div>
                <div class="card"><h3>نسبة النجاح</h3><div class="value" style="color: ${successRate > 50 ? 'var(--success)' : 'var(--danger)'}">${successRate}%</div></div>
                <div class="card"><h3>متوسط العائد</h3><div class="value">${avgRet}%</div></div>
                <div class="card"><h3>أقصى تراجع</h3><div class="value" style="color: var(--danger)">${maxDD.toFixed(2)}%</div></div>
            `;

            // 2. Main Spaghetti Chart
            const traces = data.map((tr, i) => ({
                y: tr.price_curve.map(p => ((p - tr.entry_price) / tr.entry_price) * 100),
                type: 'scatter',
                mode: 'lines',
                name: `صفقة ${i+1}`,
                line: { width: 2, opacity: 0.6 }
            }));

            const layout = {
                title: 'تداخل منحنيات الصفقات (ساعة 0 إلى ساعة 24)',
                paper_bgcolor: 'rgba(0,0,0,0)',
                plot_bgcolor: 'rgba(0,0,0,0)',
                font: { color: '#e0e0e0', family: 'Inter' },
                xaxis: { title: 'الوقت (دقائق)', gridcolor: 'rgba(255,255,255,0.05)', range: [0, 1440] },
                yaxis: { title: 'النسبة المئوية (%)', gridcolor: 'rgba(255,255,255,0.05)' }
            };

            Plotly.newPlot('mainChart', traces, layout);

            // 3. Individual Small Multiples (Top 6 only for performance)
            const indDiv = document.getElementById('individualCharts');
            indDiv.innerHTML = '';
            data.slice(0, 12).forEach((tr, i) => {
                const id = `chart_${i}`;
                const div = document.createElement('div');
                div.innerHTML = `<div id="${id}" style="height: 250px; background: rgba(0,0,0,0.2); border-radius: 10px; margin-bottom: 10px;"></div>`;
                indDiv.appendChild(div);

                const trace = {
                    y: tr.price_curve,
                    type: 'scatter',
                    mode: 'lines',
                    fill: 'tozeroy',
                    line: { color: '#00f2ff' }
                };
                
                Plotly.newPlot(id, [trace], {
                    title: { text: `صفقة ${i+1}: ${tr.signal_time}`, font: { size: 10 } },
                    margin: { l: 30, r: 10, t: 30, b: 30 },
                    paper_bgcolor: 'rgba(0,0,0,0)',
                    plot_bgcolor: 'rgba(0,0,0,0)',
                    font: { color: '#888', size: 9 },
                    xaxis: { showgrid: false },
                    yaxis: { showgrid: false }
                });
            });
        }

        // CSS Variables helper
        const style = getComputedStyle(document.body);
        const getVar = (v) => style.getPropertyValue(v).trim();

        // Init
        window.onload = () => {
            createButtons();
            updateDashboard(initialMode);
        };
    </script>
</body>
</html>
    """
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_template)
        
    print(f"✅ تم توليد لوحة التحكم التفاعلية في: {output_file}")

if __name__ == "__main__":
    generate_sovereign_dashboard()
