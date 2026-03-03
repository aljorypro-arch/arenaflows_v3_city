"""
🌳 محلل النظام (System Analyzer)
يقرأ reign_sovereign_v3.py ويبني خريطة كاملة للنظام
"""
import os
import ast
import json
from pathlib import Path

class SystemAnalyzer:
    def __init__(self, root_file, project_root):
        self.root_file = Path(root_file).resolve()
        self.project_root = Path(project_root).resolve()
        self.tree_data = {
            "name": "ArenaFlows System",
            "path": str(self.root_file),
            "children": [],
            "type": "root",
            "imports": 0,
            "lines": 0
        }
        self.visited = set()
        
    def analyze(self):
        """تحليل النظام الكامل"""
        print("🔍 بدء تحليل النظام...")
        self._analyze_file(self.root_file, self.tree_data)
        self._calculate_stats(self.tree_data)
        print(f"✅ التحليل مكتمل - تم العثور على {len(self.visited)} ملف")
        return self.tree_data
    
    def _analyze_file(self, file_path, parent_node, depth=0):
        """تحليل ملف واحد واستخراج استيراداته"""
        if depth > 10:  # حماية من التداخل اللانهائي
            return
            
        file_str = str(file_path)
        if file_str in self.visited:
            return
        
        self.visited.add(file_str)
        
        if not file_path.exists() or not file_path.is_file():
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = len(content.split('\n'))
        except Exception as e:
            print(f"⚠️ خطأ في قراءة {file_path.name}: {str(e)[:50]}")
            return
        
        # استخراج الاستيرادات
        imports = self._extract_imports(content, file_path)
        
        # إنشاء عقدة للملف الحالي
        try:
            rel_path = str(file_path.relative_to(self.project_root))
        except:
            rel_path = file_path.name
            
        file_node = {
            "name": file_path.name,
            "path": rel_path,
            "type": self._get_file_type(file_path),
            "lines": lines,
            "imports": len(imports),
            "children": []
        }
        
        parent_node["children"].append(file_node)
        
        # تحليل الملفات المستوردة
        for imp_path in imports:
            self._analyze_file(imp_path, file_node, depth + 1)
    
    def _extract_imports(self, content, current_file):
        """استخراج جميع الاستيرادات من ملف Python"""
        imports = []
        
        try:
            tree = ast.parse(content)
        except:
            return imports
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    path = self._resolve_import(alias.name, current_file)
                    if path:
                        imports.append(path)
            
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    path = self._resolve_import(node.module, current_file)
                    if path:
                        imports.append(path)
        
        return imports
    
    def _resolve_import(self, module_name, current_file):
        """تحويل اسم الوحدة إلى مسار ملف"""
        parts = module_name.split('.')
        
        # تجاهل الحزم الخارجية
        if parts[0] not in ['src', 'config_sovereign']:
            return None
        
        # بناء المسار المحتمل
        if parts[0] == 'config_sovereign':
            potential_path = self.project_root / 'config_sovereign.py'
        else:
            # استخدام os.path.join بدلاً من / للتوافق مع Windows
            potential_path = self.project_root.joinpath(*parts)
            
            # محاولة .py
            if not potential_path.exists():
                potential_path = potential_path.with_suffix('.py')
            
            # محاولة __init__.py
            if not potential_path.exists():
                dir_path = self.project_root.joinpath(*parts)
                if dir_path.is_dir():
                    potential_path = dir_path / '__init__.py'
        
        if potential_path.exists() and potential_path.is_file():
            return potential_path
        
        return None
    
    def _get_file_type(self, file_path):
        """تحديد نوع الملف بناءً على موقعه"""
        path_str = str(file_path).lower()
        
        if 'core' in path_str:
            return 'core'
        elif 'agents' in path_str or 'agent' in path_str:
            return 'agent'
        elif 'court' in path_str:
            return 'court'
        elif 'strategies' in path_str or 'strategy' in path_str:
            return 'strategy'
        elif 'execution' in path_str:
            return 'execution'
        elif 'simulator' in path_str:
            return 'simulator'
        elif 'config' in path_str:
            return 'config'
        else:
            return 'other'
    
    def _calculate_stats(self, node):
        """حساب الإحصائيات بشكل تراكمي"""
        if not node.get('children'):
            return
        
        total_lines = 0
        total_imports = 0
        
        for child in node['children']:
            self._calculate_stats(child)
            total_lines += child.get('lines', 0)
            total_imports += child.get('imports', 0)
        
        node['lines'] += total_lines
        node['imports'] += total_imports
    
    def save_json(self, output_path):
        """حفظ البيانات بصيغة JSON"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.tree_data, f, indent=2, ensure_ascii=False)
        print(f"💾 تم حفظ البيانات في: {output_path}")


if __name__ == "__main__":
    # المسارات
    script_dir = Path(__file__).parent
    project_root = script_dir.parent.parent  # arenaflows_v2_city
    root_file = project_root / "scripts" / "reign_sovereign_v3.py"
    output_json = script_dir / "system_data.json"
    
    print("🌳 محلل النظام السيادي")
    print(f"📂 المجلد الرئيسي: {project_root}")
    print(f"🎯 نقطة الانطلاق: {root_file}")
    print("-" * 60)
    
    # تحليل النظام
    analyzer = SystemAnalyzer(str(root_file), str(project_root))
    tree_data = analyzer.analyze()
    
    # حفظ النتائج
    analyzer.save_json(str(output_json))
    
    # طباعة إحصائيات
    print("\n📊 الإحصائيات:")
    print(f"   📄 إجمالي الملفات: {len(analyzer.visited)}")
    print(f"   📝 إجمالي الأسطر: {tree_data['lines']:,}")
    print(f"   🔗 إجمالي الاستيرادات: {tree_data['imports']}")
    print("\n✅ اكتمل التحليل بنجاح!")
