"""
🏃 تشغيل التحل يل والتوليد دفعة واحدة
"""
import os
import sys
import ast
import json
from pathlib import Path
from datetime import datetime

print("="*70)
print("🌳 نظام تحليل وتوليد خريطة ArenaFlows")
print("="*70)

# ===== المرحلة 1: التحليل =====
print("\n📊 المرحلة 1: تحليل النظام...")

# تحديد المسارات
script_dir = Path(__file__).parent
project_root = script_dir.parent.parent
root_file = project_root / "scripts" / "reign_sovereign_v3.py"

print(f"📂 المشروع: {project_root}")
print(f"🎯 الملف الرئيسي: {root_file}")

# بناء بيانات النظام
visited = set()
tree_data = {
    "name": "reign_sovereign_v3.py",
    "path": "scripts/reign_sovereign_v3.py",
    "type": "root",
    "imports": 0,
    "lines": 0,
    "children": []
}

def get_file_type(path_str):
    """تحديد نوع الملف"""
    path_lower = path_str.lower()
    if 'core' in path_lower: return 'core'
    if 'agent' in path_lower: return 'agent'
    if 'court' in path_lower: return 'court'
    if 'strateg' in path_lower: return 'strategy'
    if 'execution' in path_lower: return 'execution'
    if 'simulator' in path_lower: return 'simulator'
    if 'config' in path_lower: return 'config'
    return 'other'

def analyze_file(file_path, parent_node, depth=0):
    """تحليل ملف واستخراج استيراداته"""
    if depth > 8 or str(file_path) in visited:
        return
    
    visited.add(str(file_path))
    
    if not file_path.exists():
        return
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = len(content.split('\n'))
    except:
        return
    
    # استخراج الاستيرادات
    imports_list = []
    try:
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports_list.append(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports_list.append(node.module)
    except:
        pass
    
    # تصفية الاستيرادات الداخلية فقط
    local_imports = [imp for imp in imports_list if imp.startswith(('src.', 'config_'))]
    
    # إنشاء عقدة الملف
    file_node = {
        "name": file_path.name,
        "path": str(file_path.relative_to(project_root)).replace('\\', '/'),
        "type": get_file_type(str(file_path)),
        "lines": lines,
        "imports": len(local_imports),
        "children": []
    }
    
    parent_node["children"].append(file_node)
    
    # تحليل الاستيرادات
    for imp in local_imports:
        parts = imp.split('.')
        if parts[0] == 'src':
            imp_path = project_root.joinpath(*parts).with_suffix('.py')
            if imp_path.exists():
                analyze_file(imp_path, file_node, depth + 1)
            else:
                # محاولة حزمة
                pkg_path = project_root.joinpath(*parts) / '__init__.py'
                if pkg_path.exists():
                    analyze_file(pkg_path, file_node, depth + 1)
        elif parts[0].startswith('config_'):
            imp_path = project_root / f"{parts[0]}.py"
            if imp_path.exists():
                analyze_file(imp_path, file_node, depth + 1)

# بدء التحليل
analyze_file(root_file, tree_data)

# حساب الإحصائيات
def calc_stats(node):
    total_lines = node.get('lines', 0)
    total_imports = node.get('imports', 0)
    for child in node.get('children', []):
        calc_stats(child)
        total_lines += child.get('lines', 0)
        total_imports += child.get('imports', 0)
    node['lines'] = total_lines
    node['imports'] = total_imports

calc_stats(tree_data)

print(f"✅ تم تحليل {len(visited)} ملف")
print(f"📝 إجمالي الأسطر: {tree_data['lines']:,}")
print(f"🔗 إجمالي الاستيرادات: {tree_data['imports']}")

# حفظ JSON
json_file = script_dir / "system_data.json"
with open(json_file, 'w', encoding='utf-8') as f:
    json.dump(tree_data, f, indent=2, ensure_ascii=False)
print(f"💾 تم حفظ البيانات: {json_file.name}")

# ===== المرحلة 2: توليد HTML =====
print("\n🎨 المرحلة 2: توليد الخريطة التفاعلية...")

# ألوان الأنواع
type_colors = {
    "root": "#FFD700",
    "core": "#FF6B6B",
    "agent": "#4ECDC4",
    "court": "#95E1D3",
    "strategy": "#F38181",
    "execution": "#AA96DA",
    "simulator": "#FCBAD3",
    "config": "#A8E6CF",
    "other": "#CCCCCC"
}

html_file = script_dir / "system_treemap.html"

with open(html_file, 'w', encoding='utf-8') as f:
    f.write(f"""<!DOCTYPE html>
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
        }}
        
        #header {{
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            background: rgba(0, 0, 0, 0.85);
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
            background-clip: text;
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
            cursor: move;
        }}
        
        #legend {{
            position: fixed;
            bottom: 20px;
            left: 50%;
            transform: translateX(-50%);
            background: rgba(0, 0, 0, 0.85);
            padding: 15px 30px;
            border-radius: 10px;
            display: flex;
            gap: 25px;
            backdrop-filter: blur(10px);
            flex-wrap: wrap;
            max-width: 90%;
            justify-content: center;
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
            background: rgba(0, 0, 0, 0.95);
            color: white;
            padding: 15px 20px;
            border-radius: 8px;
            display: none;
            pointer-events: none;
            z-index: 2000;
            font-size: 0.9em;
            max-width: 350px;
            border: 2px solid #FFD700;
        }}
        
        .tooltip-title {{
            font-weight: bold;
            margin-bottom: 8px;
            color: #FFD700;
            font-size: 1.1em;
        }}
        
        .tooltip-info {{
            margin: 4px 0;
            color: #ddd;
        }}
    </style>
</head>
<body>
    <div id="header">
        <h1>🌳 خريطة نظام ArenaFlows الكاملة</h1>
        <div id="stats">
            <div class="stat">
                <span class="stat-icon">📄</span>
                <span>الملفات: <strong>{len(visited)}</strong></span>
            </div>
            <div class="stat">
                <span class="stat-icon">📝</span>
                <span>الأسطر: <strong>{tree_data['lines']:,}</strong></span>
            </div>
            <div class="stat">
                <span class="stat-icon">🔗</span>
                <span>الاستيرادات: <strong>{tree_data['imports']}</strong></span>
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
        <div class="legend-item">
            <div class="legend-color" style="background: {type_colors['config']}"></div>
            <span>الإعدادات</span>
        </div>
    </div>
    
    <div id="tooltip"></div>
    
    <script>
        const systemData = {json.dumps(tree_data, ensure_ascii=False)};
        const typeColors = {json.dumps(type_colors)};
        
        const canvas = document.getElementById('treemap');
        const ctx = canvas.getContext('2d');
        const tooltip = document.getElementById('tooltip');
        
        function resizeCanvas() {{
            const container = document.getElementById('container');
            canvas.width = container.clientWidth;
            canvas.height = container.clientHeight;
            drawTreeMap();
        }}
        
        window.addEventListener('resize', resizeCanvas);
        resizeCanvas();
        
        let zoomLevel = 1;
        let offsetX = 0;
        let offsetY = 0;
        let isDragging = false;
        let lastX = 0;
        let lastY = 0;
        let hoveredNode = null;
        let allRects = [];
        
        function squarify(node, x, y, width, height) {{
            if (!node.children || node.children.length === 0) {{
                return [];
            }}
            
            const totalValue = node.children.reduce((sum, child) => sum + Math.max(child.lines || 1, 1), 0);
            const children = [...node.children].sort((a, b) => (b.lines || 1) - (a.lines || 1));
            
            let rects = [];
            let remaining = children.slice();
            let currentX = x;
            let currentY = y;
            let remainingWidth = width;
            let remainingHeight = height;
            
            while (remaining.length > 0) {{
                const child = remaining.shift();
                const value = Math.max(child.lines || 1, 1);
                const ratio = value / totalValue;
                
                let childWidth, childHeight;
                
                if (remainingWidth > remainingHeight) {{
                    childWidth = Math.max(remainingWidth * ratio, 10);
                    childHeight = remainingHeight;
                    
                    rects.push({{node: child, x: currentX, y: currentY, width: childWidth, height: childHeight}});
                    const childRects = squarify(child, currentX + 3, currentY + 3, childWidth - 6, childHeight - 6);
                    rects = rects.concat(childRects);
                    
                    currentX += childWidth;
                    remainingWidth -= childWidth;
                }} else {{
                    childWidth = remainingWidth;
                    childHeight = Math.max(remainingHeight * ratio, 10);
                    
                    rects.push({{node: child, x: currentX, y: currentY, width: childWidth, height: childHeight}});
                    const childRects = squarify(child, currentX + 3, currentY + 3, childWidth - 6, childHeight - 6);
                    rects = rects.concat(childRects);
                    
                    currentY += childHeight;
                    remainingHeight -= childHeight;
                }}
            }}
            
            return rects;
        }}
        
        function drawTreeMap() {{
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            
            ctx.save();
            ctx.translate(offsetX, offsetY);
            ctx.scale(zoomLevel, zoomLevel);
            
            allRects = squarify(systemData, 10, 10, (canvas.width - 20) / zoomLevel, (canvas.height - 20) / zoomLevel);
            
            allRects.forEach(rect => {{
                const {{node, x, y, width, height}} = rect;
                
                const color = typeColors[node.type] || typeColors['other'];
                
                if (hoveredNode === node) {{
                    ctx.shadowBlur = 25;
                    ctx.shadowColor = '#FFD700';
                    ctx.fillStyle = adjustBrightness(color, 1.3);
                }} else {{
                    ctx.shadowBlur = 0;
                    ctx.fillStyle = color;
                }}
                
                ctx.fillRect(x, y, width, height);
                
                ctx.strokeStyle = 'rgba(255, 255, 255, 0.4)';
                ctx.lineWidth = 2;
                ctx.strokeRect(x, y, width, height);
                
                if (width > 60 && height > 35) {{
                    ctx.fillStyle = '#000';
                    ctx.font = 'bold 13px Arial';
                    ctx.textAlign = 'center';
                    ctx.textBaseline = 'middle';
                    
                    const text = node.name.length > 20 ? node.name.substring(0, 18) + '...' : node.name;
                    ctx.fillText(text, x + width / 2, y + height / 2 - 10);
                    
                    if (height > 55) {{
                        ctx.font = '11px Arial';
                        ctx.fillText(`${{node.lines.toLocaleString()}} سطر`, x + width / 2, y + height / 2 + 10);
                    }}
                }}
            }});
            
            ctx.restore();
        }}
        
        function adjustBrightness(color, factor) {{
            const hex = color.replace('#', '');
            const r = Math.min(255, parseInt(hex.substr(0, 2), 16) * factor);
            const g = Math.min(255, parseInt(hex.substr(2, 2), 16) * factor);
            const b = Math.min(255, parseInt(hex.substr(4, 2), 16) * factor);
            return `rgb(${{r}}, ${{g}}, ${{b}})`;
        }}
        
        canvas.addEventListener('mousedown', (e) => {{
            isDragging = true;
            lastX = e.clientX;
            lastY = e.clientY;
            canvas.style.cursor = 'grabbing';
        }});
        
        canvas.addEventListener('mousemove', (e) => {{
            if (isDragging) {{
                offsetX += e.clientX - lastX;
                offsetY += e.clientY - lastY;
                lastX = e.clientX;
                lastY = e.clientY;
                drawTreeMap();
            }} else {{
                const rect = canvas.getBoundingClientRect();
                const x = (e.clientX - rect.left - offsetX) / zoomLevel;
                const y = (e.clientY - rect.top - offsetY) / zoomLevel;
                
                let found = null;
                for (const r of allRects) {{
                    if (x >= r.x && x <= r.x + r.width && y >= r.y && y <= r.y + r.height) {{
                        found = r.node;
                    }}
                }}
                
                if (found !== hoveredNode) {{
                    hoveredNode = found;
                    drawTreeMap();
                }}
                
                if (hoveredNode) {{
                    tooltip.innerHTML = `
                        <div class="tooltip-title">${{hoveredNode.name}}</div>
                        <div class="tooltip-info">📂 النوع: ${{hoveredNode.type}}</div>
                        <div class="tooltip-info">📝 الأسطر: ${{hoveredNode.lines.toLocaleString()}}</div>
                        <div class="tooltip-info">🔗 الاستيرادات: ${{hoveredNode.imports}}</div>
                        <div class="tooltip-info">📍 المسار: ${{hoveredNode.path}}</div>
                    `;
                    tooltip.style.display = 'block';
                    tooltip.style.left = Math.min(e.clientX + 15, window.innerWidth - 370) + 'px';
                    tooltip.style.top = e.clientY + 15 + 'px';
                }} else {{
                    tooltip.style.display = 'none';
                }}
            }}
        }});
        
        canvas.addEventListener('mouseup', () => {{
            isDragging = false;
            canvas.style.cursor = 'move';
        }});
        
        canvas.addEventListener('mouseleave', () => {{
            isDragging = false;
            tooltip.style.display = 'none';
            hoveredNode = null;
            drawTreeMap();
        }});
        
        canvas.addEventListener('wheel', (e) => {{
            e.preventDefault();
            const delta = e.deltaY > 0 ? 0.9 : 1.1;
            const newZoom = zoomLevel * delta;
            if (newZoom >= 0.5 && newZoom <= 5) {{
                zoomLevel = newZoom;
                drawTreeMap();
            }}
        }});
    </script>
</body>
</html>""")

print(f"✅ تم إنشاء الخريطة: {html_file.name}")
print("\n" + "="*70)
print("🎉 اكتمل التحليل والتوليد بنجاح!")
print(f"📂 الملفات المولدة في: {script_dir}")
print(f"   • {json_file.name} - بيانات النظام")
print(f"   • {html_file.name} - الخريطة التفاعلية")
print("="*70)
print("\n💡 لإعادة التوليد في المستقبل، شغل هذا الملف مرة أخرى")
