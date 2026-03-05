"""
🎨 مولد الخريطة الذهنية التفاعلية (TreeMap Generator)
يقرأ البيانات من system_data.json ويولد صفحة HTML مع Canvas 3D
"""
import json
from pathlib import Path
from datetime import datetime

def generate_html(data: dict, output_path: str):
    """توليد صفحة HTML تفاعلية مع Canvas 3D"""
    
    # ألوان حسب نوع الملف
    type_colors = {
        "root": "#FFD700",      # ذهبي
        "core": "#FF6B6B",      # أحمر
        "agent": "#4ECDC4",     # سماوي
        "court": "#95E1D3",     # أخضر فاتح
        "strategy": "#F38181",  # وردي
        "execution": "#AA96DA", # بنفسجي
        "simulator": "#FCBAD3", # زهري
        "config": "#A8E6CF",    # أخضر
        "other": "#CCCCCC"      # رمادي
    }
    
    html_content = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🌳 ArenaFlows System TreeMap</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #ffffff;
            overflow: hidden;
            direction: rtl;
        }}
        
        #header {{
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            background: rgba(0, 0, 0, 0.8);
            padding: 20px;
            text-align: center;
            z-index: 1000;
            backdrop-filter: blur(10px);
        }}
        
        h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
            background: linear-gradient(45deg, #FFD700, #FFA500);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        
        #stats {{
            display: flex;
            justify-content: center;
            gap: 40px;
            margin-top: 15px;
            font-size: 1.1em;
        }}
        
        .stat {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        
        .stat-icon {{
            font-size: 1.5em;
        }}
        
        #container {{
            position: fixed;
            top: 140px;
            left: 20px;
            right: 20px;
            bottom: 80px;
        }}
        
        #treemap {{
            width: 100%;
            height: 100%;
            border: 3px solid rgba(255, 215, 0, 0.5);
            border-radius: 15px;
            background: rgba(0, 0, 0, 0.3);
            cursor: grab;
        }}
        
        #treemap:active {{
            cursor: grabbing;
        }}
        
        #legend {{
            position: fixed;
            bottom: 20px;
            left: 50%;
            transform: translateX(-50%);
            background: rgba(0, 0, 0, 0.8);
            padding: 15px 30px;
            border-radius: 10px;
            display: flex;
            gap: 25px;
            backdrop-filter: blur(10px);
        }}
        
        .legend-item {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.9em;
        }}
        
        .legend-color {{
            width: 20px;
            height: 20px;
            border-radius: 4px;
            border: 1px solid rgba(255, 255, 255, 0.3);
        }}
        
        #tooltip {{
            position: fixed;
            background: rgba(0, 0, 0, 0.9);
            color: white;
            padding: 12px 18px;
            border-radius: 8px;
            display: none;
            pointer-events: none;
            z-index: 2000;
            font-size: 0.9em;
            max-width: 300px;
            border: 2px solid #FFD700;
        }}
        
        .tooltip-title {{
            font-weight: bold;
            margin-bottom: 5px;
            color: #FFD700;
        }}
        
        .tooltip-info {{
            margin: 3px 0;
            color: #ccc;
        }}
    </style>
</head>
<body>
    <div id="header">
        <h1>🌳 خريطة نظام ArenaFlows</h1>
        <div id="stats">
            <div class="stat">
                <span class="stat-icon">📄</span>
                <span>الملفات: <strong>{data.get('imports', 0)}</strong></span>
            </div>
            <div class="stat">
                <span class="stat-icon">📝</span>
                <span>الأسطر: <strong>{data.get('lines', 0):,}</strong></span>
            </div>
            <div class="stat">
                <span class="stat-icon">⏰</span>
                <span>التحديث: <strong>{datetime.now().strftime('%Y-%m-%d %H:%M')}</strong></span>
            </div>
        </div>
    </div>
    
    <div id="container">
        <canvas id="treemap"></canvas>
    </div>
    
    <div id="legend">
        <div class="legend-item">
            <div class="legend-color" style="background: {type_colors['root']}"></div>
            <span>الجذر (Root)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: {type_colors['core']}"></div>
            <span>النواة (Core)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: {type_colors['agent']}"></div>
            <span>الوكلاء (Agents)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: {type_colors['court']}"></div>
            <span>المحكمة (Court)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: {type_colors['strategy']}"></div>
            <span>الاستراتيجيات</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: {type_colors['execution']}"></div>
            <span>التنفيذ</span>
        </div>
    </div>
    
    <div id="tooltip"></div>
    
    <script>
        // البيانات
        const systemData = {json.dumps(data, ensure_ascii=False, indent=2)};
        
        // ألوان الأنواع
        const typeColors = {json.dumps(type_colors)};
        
        // إعداد Canvas
        const canvas = document.getElementById('treemap');
        const ctx = canvas.getContext('2d');
        const tooltip = document.getElementById('tooltip');
        
        // ضبط الحجم
        function resizeCanvas() {{
            const container = document.getElementById('container');
            canvas.width = container.clientWidth;
            canvas.height = container.clientHeight;
            drawTreeMap();
        }}
        
        window.addEventListener('resize', resizeCanvas);
        resizeCanvas();
        
        // متغيرات التفاعل
        let zoomLevel = 1;
        let offsetX = 0;
        let offsetY = 0;
        let isDragging = false;
        let lastX = 0;
        let lastY = 0;
        let hoveredNode = null;
        
        // خوارزمية TreeMap (Squarified Algorithm)
        function squarify(node, x, y, width, height) {{
            if (!node.children || node.children.length === 0) {{
                return [{{ node, x, y, width, height }}];
            }}
            
            const totalValue = node.children.reduce((sum, child) => sum + (child.lines || 1), 0);
            const children = [...node.children].sort((a, b) => (b.lines || 1) - (a.lines || 1));
            
            let rects = [];
            let currentX = x;
            let currentY = y;
            let remainingWidth = width;
            let remainingHeight = height;
            
            for (const child of children) {{
                const value = child.lines || 1;
                const ratio = value / totalValue;
                
                let childWidth, childHeight;
                
                if (remainingWidth > remainingHeight) {{
                    childWidth = remainingWidth * ratio;
                    childHeight = remainingHeight;
                    
                    rects.push({{ node: child, x: currentX, y: currentY, width: childWidth, height: childHeight }});
                    rects = rects.concat(squarify(child, currentX + 2, currentY + 2, childWidth - 4, childHeight - 4));
                    
                    currentX += childWidth;
                    remainingWidth -= childWidth;
                }} else {{
                    childWidth = remainingWidth;
                    childHeight = remainingHeight * ratio;
                    
                    rects.push({{ node: child, x: currentX, y: currentY, width: childWidth, height: childHeight }});
                    rects = rects.concat(squarify(child, currentX + 2, currentY + 2, childWidth - 4, childHeight - 4));
                    
                    currentY += childHeight;
                    remainingHeight -= childHeight;
                }}
            }}
            
            return rects;
        }}
        
        // رسم TreeMap
        function drawTreeMap() {{
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            
            ctx.save();
            ctx.translate(offsetX, offsetY);
            ctx.scale(zoomLevel, zoomLevel);
            
            const rects = squarify(systemData, 0, 0, canvas.width / zoomLevel, canvas.height / zoomLevel);
            
            rects.forEach(rect => {{
                const {{ node, x, y, width, height }} = rect;
                
                // لون الخلفية
                const color = typeColors[node.type] || typeColors['other'];
                ctx.fillStyle = color;
                
                // تأثير التمرير
                if (hoveredNode === node) {{
                    ctx.shadowBlur = 20;
                    ctx.shadowColor = '#FFD700';
                }} else {{
                    ctx.shadowBlur = 0;
                }}
                
                // رسم المستطيل
                ctx.fillRect(x, y, width, height);
                
                // الحدود
                ctx.strokeStyle = 'rgba(255, 255, 255, 0.3)';
                ctx.lineWidth = 2;
                ctx.strokeRect(x, y, width, height);
                
                // النص
                if (width > 50 && height > 30) {{
                    ctx.fillStyle = '#000';
                    ctx.font = 'bold 12px Arial';
                    ctx.textAlign = 'center';
                    ctx.textBaseline = 'middle';
                    
                    const text = node.name;
                    const maxWidth = width - 10;
                    ctx.fillText(text, x + width / 2, y + height / 2, maxWidth);
                    
                    if (height > 50) {{
                        ctx.font = '10px Arial';
                        ctx.fillText(`${{node.lines}} سطر`, x + width / 2, y + height / 2 + 15, maxWidth);
                    }}
                }}
            }});
            
            ctx.restore();
        }}
        
        // التفاعل بالماوس
        canvas.addEventListener('mousedown', (e) => {{
            isDragging = true;
            lastX = e.clientX;
            lastY = e.clientY;
        }});
        
        canvas.addEventListener('mousemove', (e) => {{
            if (isDragging) {{
                offsetX += e.clientX - lastX;
                offsetY += e.clientY - lastY;
                lastX = e.clientX;
                lastY = e.clientY;
                drawTreeMap();
            }} else {{
                // عرض Tooltip
                const rect = canvas.getBoundingClientRect();
                const x = (e.clientX - rect.left - offsetX) / zoomLevel;
                const y = (e.clientY - rect.top - offsetY) / zoomLevel;
                
                const rects = squarify(systemData, 0, 0, canvas.width / zoomLevel, canvas.height / zoomLevel);
                hoveredNode = null;
                
                for (const r of rects) {{
                    if (x >= r.x && x <= r.x + r.width && y >= r.y && y <= r.y + r.height) {{
                        hoveredNode = r.node;
                        break;
                    }}
                }}
                
                if (hoveredNode) {{
                    tooltip.innerHTML = `
                        <div class="tooltip-title">${{hoveredNode.name}}</div>
                        <div class="tooltip-info">📂 النوع: ${{hoveredNode.type}}</div>
                        <div class="tooltip-info">📝 الأسطر: ${{hoveredNode.lines || 0}}</div>
                        <div class="tooltip-info">🔗 الاستيرادات: ${{hoveredNode.imports || 0}}</div>
                        <div class="tooltip-info">📍 المسار: ${{hoveredNode.path}}</div>
                    `;
                    tooltip.style.display = 'block';
                    tooltip.style.left = e.clientX + 15 + 'px';
                    tooltip.style.top = e.clientY + 15 + 'px';
                }} else {{
                    tooltip.style.display = 'none';
                }}
                
                drawTreeMap();
            }}
        }});
        
        canvas.addEventListener('mouseup', () => {{
            isDragging = false;
        }});
        
        canvas.addEventListener('mouseleave', () => {{
            isDragging = false;
            tooltip.style.display = 'none';
        }});
        
        // التكبير/التصغير
        canvas.addEventListener('wheel', (e) => {{
            e.preventDefault();
            const delta = e.deltaY > 0 ? 0.9 : 1.1;
            zoomLevel *= delta;
            zoomLevel = Math.max(0.5, Math.min(zoomLevel, 5));
            drawTreeMap();
        }});
        
        // رسم أولي
        drawTreeMap();
    </script>
</body>
</html>"""
    
    # حفظ الملف
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ تم إنشاء الخريطة التفاعلية: {output_path}")


def main():
    """نقطة الدخول الرئيسية"""
    # المسارات
    data_file = Path(__file__).parent / "system_data.json"
    output_file = Path(__file__).parent / "system_treemap.html"
    
    print("🎨 مولد الخريطة الذهنية التفاعلية")
    print(f"📂 قراءة البيانات من: {data_file}")
    print("-" * 60)
    
    # قراءة البيانات
    if not data_file.exists():
        print("❌ لم يتم العثور على ملف البيانات!")
        print("⚠️ قم بتشغيل analyze_system.py أولاً")
        return
    
    with open(data_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # توليد HTML
    generate_html(data, str(output_file))
    
    print(f"🌐 افتح الملف في المتصفح: {output_file}")
    print("\n✅ اكتمل التوليد بنجاح!")


if __name__ == "__main__":
    main()
